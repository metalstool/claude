# 요리 이론 인스타그램 콘텐츠 만들기

주제를 주면 Claude가 카드뉴스 문구, 캡션, 해시태그를 쓰고 1080x1350 카드 이미지까지 만들어요.
지금은 콘텐츠 제작까지만 돼요. 인스타그램 업로드는 직접 하세요.

## 처음 설치 (Windows PowerShell)

1. [Python](https://www.python.org/downloads/) 3.10 이상을 설치하세요. 설치 첫 화면에서 **Add python.exe to PATH**를 체크하세요.
2. 이 저장소를 내려받은 폴더에서 실행하세요.

   ```powershell
   python -m venv .venv
   .venv\Scripts\python -m pip install -r requirements.txt
   Copy-Item .env.example .env
   notepad .env
   ```

3. 열린 `.env`의 `ANTHROPIC_API_KEY=` 뒤에 [Claude Console](https://platform.claude.com)에서 만든 API 키를 붙여 넣고 저장하세요.
   `ant` CLI가 있다면 키 대신 로그인해도 돼요. 이때는 `.env`에서 `ANTHROPIC_API_KEY=` 줄을 지우세요.
   `ant auth login   # or set ANTHROPIC_API_KEY, ant CLI: https://platform.claude.com/docs/en/cli-sdks-libraries/cli/quickstart`

API 사용료는 claude.ai 구독과 별도로 나와요. 기본 모델인 Claude Opus 5.6을 쓰면 요청 데이터가 30일 동안 보관돼요.
API 키는 다른 사람에게 보여 주거나 채팅에 붙여 넣지 마세요.

## 사용법

```powershell
.venv\Scripts\python -m insta_auto ideas -n 5
.venv\Scripts\python -m insta_auto make "마이야르 반응"
.venv\Scripts\python -m insta_auto list
```

- `ideas`: 이미 만든 주제를 빼고 새 주제를 추천해요.
- `make`: `posts` 폴더 안에 게시물 폴더를 만들어요. 카드(`card_01.jpg`부터), `caption.txt`, 원본 문구(`post.json`)가 들어 있어요.
- `list`: 만든 게시물 목록을 보여 줘요.

`make`가 끝나면 게시 전에 확인할 내용이 나와요. AI가 틀릴 수 있으니 온도, 시간, 식품 안전 내용은 꼭 직접 확인하세요.

문구를 고치려면 `post.json`을 메모장으로 수정한 뒤 카드와 캡션을 다시 만드세요.

```powershell
.venv\Scripts\python -m insta_auto render "posts\게시물폴더이름"
```

## 다음 단계

예약 게시, 성과 리포트, 댓글 답장 초안은 아직 없어요. 비즈니스 또는 크리에이터 계정과 Meta 개발자 앱이 필요해요.
