# 카페 홍보 AI

매장명, 메뉴, 주제, 말투를 입력하면 당근 소식·인스타그램·네이버 블로그용 한국어 홍보 글과 사진 촬영 아이디어를 만듭니다. 본문 최대 글자 수는 1~2,000자에서 직접 설정할 수 있습니다. 채널별 기본값은 당근 150자, 인스타그램 250자, 네이버 블로그 650자입니다. 공백은 포함하고 제목은 별도로 계산합니다. 최근 초안 5개는 현재 브라우저 세션에 표시됩니다.

## GitHub에 올리기

1. ZIP 압축을 풉니다.
2. [GitHub 새 저장소](https://github.com/new)에서 `cafe-promo-ai`라는 **Private** 저장소를 만듭니다.
3. 펼친 폴더 안의 파일을 저장소 루트에 올립니다. `.gitignore`와 `.streamlit/config.toml`도 포함합니다.
4. 파일을 저장한 브랜치가 `main`인지 확인합니다.

GitHub CLI로 한 번에 진행하려면 압축을 푼 프로젝트 폴더에서 다음을 실행합니다.

```sh
gh auth login
git init -b main
git add .
git commit -m "Add cafe promotion app"
gh repo create cafe-promo-ai --private --source=. --push
```

## Streamlit Community Cloud에 배포하기

1. [Streamlit Community Cloud](https://share.streamlit.io/)에서 GitHub 계정을 연결합니다.
2. **Create app → Yup, I have an app**을 눌러 저장소를 고릅니다.
3. 브랜치에 `main`, 메인 파일 경로에 `app.py`를 입력합니다.
4. 실제 AI 생성을 사용하려면 **Advanced settings → Secrets**에 아래 형식을 입력합니다. 키가 없으면 이 단계를 건너뛰고 예시 문구를 만들어 볼 수 있습니다.

```toml
OPENAI_API_KEY = "본인의 OpenAI API 키"
```

5. **Deploy**를 누르고 앱 주소에서 예시 또는 실제 AI 글 생성을 확인합니다. **App settings → Sharing**에서 초대된 사람만 접속할 수 있는지 확인합니다.

API 키는 저장소나 채팅에 올리지 않습니다. API 호출은 ChatGPT 구독과 별도로 과금될 수 있습니다. 이 버전은 매장 내부나 초대 사용자 테스트용이며, 사용자별 호출 한도와 결제는 제공하지 않습니다.

[Streamlit 공식 배포 안내](https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/deploy)

## 내 컴퓨터에서 실행

Python 3.12 권장.

```sh
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

로컬에서 실제 AI 생성을 쓰려면 `.streamlit/secrets.toml`을 만들어 위와 같은 형식으로 키를 넣고 앱을 다시 시작합니다. 기본 모델은 `gpt-4.1-mini`이며 서버 설정의 `OPENAI_MODEL`로 변경할 수 있습니다.
