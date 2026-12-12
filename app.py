import logging
import os

import streamlit as st

from generator import CHANNELS, Brief, demo, generate

st.set_page_config(page_title="카페 홍보 AI", page_icon="☕", layout="centered")
st.title("카페 홍보 AI")
st.write("오늘 소개할 메뉴와 매장 소식을 입력하면 채널에 맞는 홍보 글을 만들어 드려요.")
api_key = os.getenv("OPENAI_API_KEY", "").strip()
if not api_key:
    st.info("체험 모드 · 입력한 내용으로 예시 문구를 만듭니다. AI 생성은 배포 설정에서 켤 수 있어요.")

topics = ["메뉴 소개", "커피 상식", "계절 이야기", "이벤트 홍보", "매장 안내", "직접 입력"]
st.session_state.setdefault("drafts", [])

with st.container(border=True):
    st.subheader("홍보 글 만들기")
    channel = st.selectbox("게시 채널", list(CHANNELS))
    recommended_limit = CHANNELS[channel][0]
    with st.form("brief"):
        store = st.text_input("매장 이름", placeholder="예: 이디야 세종첫마을점", max_chars=60)
        menu = st.text_input("소개할 메뉴 (선택)", placeholder="예: 디카페인 콜드브루", max_chars=60)
        left, right = st.columns(2)
        body_limit = left.number_input(
            "본문 최대 글자 수",
            min_value=1,
            max_value=2000,
            value=recommended_limit,
            step=1,
            key=f"body_limit_{channel}",
            help=f"추천 {recommended_limit}자. 공백을 포함하며 제목은 별도로 계산합니다.",
        )
        tone = right.selectbox("말투", ["따뜻하고 친근하게", "차분하고 담백하게", "밝고 경쾌하게"])
        topic = st.selectbox("글 주제", topics)
        custom = st.text_input("직접 입력할 주제 (선택)", max_chars=60)
        facts = st.text_area(
            "글에 넣을 매장 정보 (선택)",
            placeholder="예: 가격 4,700원 · 행사 날짜 · 매장 특징",
            max_chars=700,
        )
        submitted = st.form_submit_button(
            "AI 홍보 글 만들기" if api_key else "예시 홍보 글 만들기",
            type="primary",
            use_container_width=True,
        )

if submitted:
    subject = custom.strip() if topic == "직접 입력" else topic
    if not store.strip() or not subject:
        st.error("매장 이름을 입력해 주세요. 주제를 ‘직접 입력’으로 선택했다면 주제도 적어 주세요.")
    else:
        brief = Brief(store.strip(), menu.strip(), channel, subject, tone, facts.strip(), body_limit=body_limit)
        drafts = st.session_state.drafts
        try:
            with st.spinner("홍보 글을 작성하고 있어요…"):
                result = generate(
                    brief, api_key, os.getenv("OPENAI_MODEL", "gpt-4.1-mini"),
                    [item["title"] for item in drafts],
                ) if api_key else demo(brief)
            st.session_state.drafts = [
                {"channel": channel, "demo": not api_key, "body_limit": body_limit, **result}, *drafts
            ][:5]
        except Exception as exc:
            logging.getLogger(__name__).warning("Draft generation failed: %s", type(exc).__name__)
            st.error("글을 생성하지 못했어요. 잠시 후 다시 시도해 주세요. 문제가 계속되면 API 설정을 확인해 주세요.")

if st.session_state.drafts:
    latest, *previous = st.session_state.drafts
    st.subheader("홍보 글 초안")
    label = "예시" if latest["demo"] else "AI 생성"
    length = f"{len(latest['body'])}자"
    if "body_limit" in latest:
        length += f" / 최대 {latest['body_limit']}자"
    st.caption(f"{latest['channel']} · {label} · 본문 {length}")
    st.code(f"{latest['title']}\n\n{latest['body']}", language=None, wrap_lines=True)
    with st.expander("사진 촬영 아이디어"):
        st.text(latest["image"])
    if previous:
        with st.expander("이 창에서 만든 최근 초안"):
            for item in previous:
                st.caption(item["channel"])
                st.code(f"{item['title']}\n\n{item['body']}", language=None, wrap_lines=True)
