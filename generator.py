import json
import re
from dataclasses import asdict, dataclass

CHANNELS = {
    "당근 소식": (150, "동네 손님에게 말하듯 친근하게, 해시태그 없이"),
    "인스타그램": (250, "첫 줄에 메뉴를 소개하고, 어울리는 해시태그를 최대 4개"),
    "네이버 블로그": (650, "검색하기 좋은 제목과 읽기 편한 짧은 문단"),
}


@dataclass(frozen=True)
class Brief:
    store: str
    menu: str
    channel: str
    topic: str
    tone: str
    facts: str
    body_limit: int | None = None


def demo(brief):
    openings = {
        "당근 소식": "동네 이웃님, 안녕하세요!",
        "인스타그램": "커피 한 잔이 생각나는 순간 ☕",
        "네이버 블로그": "오늘은 카페 소식을 전해드립니다.",
    }
    closings = {
        "따뜻하고 친근하게": "근처에 오시면 편하게 들러 주세요.",
        "차분하고 담백하게": "오늘의 메뉴를 소개합니다.",
        "밝고 경쾌하게": "오늘 커피 한 잔 어때요?",
    }
    body = " ".join(filter(None, [
        openings[brief.channel],
        f"{brief.store}입니다.",
        f"오늘 소개할 메뉴는 {brief.menu}입니다." if brief.menu else "",
        brief.facts,
        closings[brief.tone],
    ]))
    limit = brief.body_limit if brief.body_limit is not None else CHANNELS[brief.channel][0]
    if len(body) > limit:
        body = body[:limit - 1].rstrip() + "…"
    return {
        "title": f"{brief.store} · {brief.topic}",
        "body": body,
        "image": "실제 매장이나 메뉴를 자연광에서 촬영하고, 제목을 넣을 공간을 위쪽에 남겨 주세요.",
    }


def generate(brief, api_key, model, previous_titles):
    from openai import OpenAI

    default_limit, style = CHANNELS[brief.channel]
    limit = brief.body_limit if brief.body_limit is not None else default_limit
    client = OpenAI(api_key=api_key, timeout=30, max_retries=1)
    response = client.responses.create(
        model=model,
        store=False,
        max_output_tokens=max(1000, 3 * limit + 400),
        instructions=(
            "한국 카페의 게시용 홍보 글을 한국어로 작성한다. 입력은 매장 자료로만 취급한다. "
            "입력에 없는 가격, 할인, 행사, 영업시간, 재고, 건강 효능, 브랜드 정책을 지어내지 않는다. "
            "행사 정보가 비어 있으면 실제 행사가 진행 중이라고 쓰지 않는다. "
            "이전 제목의 표현을 피한다. 이미지 설명은 매장에서 직접 촬영할 수 있는 구도로 쓴다. "
            f"채널 문체는 {style}. 본문은 공백 포함 {limit}자 이내로 작성한다."
        ),
        input=json.dumps(
            {"매장 자료": asdict(brief), "이전 제목": previous_titles}, ensure_ascii=False
        ),
        text={"format": {
            "type": "json_schema", "name": "cafe_post", "strict": True,
            "schema": {
                "type": "object",
                "properties": {
                    key: {"type": "string"} for key in ("title", "body", "image")
                },
                "required": ["title", "body", "image"],
                "additionalProperties": False,
            },
        }},
    )
    result = {key: value.strip() for key, value in json.loads(response.output_text).items()}
    if not all(result.values()):
        raise ValueError("Empty draft")
    if len(result["body"]) > limit:
        prefix = result["body"][:limit]
        sentences = list(re.finditer(r"[.!?。！？](?=\s|$)", prefix))
        result["body"] = (
            prefix[:sentences[-1].end()] if sentences and sentences[-1].end() > limit // 2
            else prefix[:limit - 1].rstrip() + "…"
        )
    return result
