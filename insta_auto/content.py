"""Claude로 요리 이론 게시물(슬라이드, 캡션, 해시태그)을 생성한다."""

import anthropic
from pydantic import BaseModel, Field, ValidationError

MODEL = "claude-opus-5-6"
MAX_CAPTION = 2200  # 인스타그램 캡션 글자 수 한도 (해시태그 포함)

SYSTEM = """당신은 한국어 요리 이론 인스타그램 계정의 편집자입니다.
집에서 요리하는 사람이 '왜 그렇게 되는지'를 이해하고 바로 써먹게 돕습니다.

- 과학적으로 확립된 내용만 쓰고, 온도·시간·비율은 널리 인정되는 값만 적습니다.
- 흔한 속설(예: 고기를 지지면 육즙이 갇힌다)은 사실처럼 쓰지 않습니다.
- 식품 안전에 관한 내용은 보수적인 기준을 따릅니다.
- 쉬운 말과 자연스러운 존댓말로 쓰고, 전문 용어는 처음 나올 때 풀어 줍니다.
- 카드에는 이모지를 쓰지 않습니다."""


class GenerationError(RuntimeError):
    """사용자에게 그대로 보여 줄 수 있는 생성 실패 메시지."""


class Slide(BaseModel):
    heading: str = Field(description="카드 제목, 공백 포함 20자 이내")
    body: str = Field(description="카드 본문, 공백 포함 110자 이내")


class Post(BaseModel):
    title: str = Field(description="표지 제목, 공백 포함 24자 이내")
    hook: str = Field(description="표지 부제, 넘겨 보고 싶게 하는 한 문장, 45자 이내")
    slides: list[Slide] = Field(description="본문 카드 5~7장. 원리, 예시, 실전 적용 순서")
    caption: str = Field(description="캡션 본문, 300~700자, 해시태그 제외")
    hashtags: list[str] = Field(description="관련성 높은 해시태그 5개, # 없이")
    fact_checks: list[str] = Field(
        description="게시 전에 사람이 확인해야 할 수치나 주장. 없으면 빈 목록"
    )

    def full_caption(self) -> str:
        tags = " ".join("#" + t.lstrip("#").replace(" ", "") for t in self.hashtags)
        return f"{self.caption.strip()}\n\n{tags}".strip()


class Ideas(BaseModel):
    topics: list[str] = Field(description="게시물 주제 목록, 각 30자 이내")


def _ask(prompt: str, output: type[BaseModel], client=None):
    try:
        client = client or anthropic.Anthropic()
        response = client.beta.messages.parse(
            model=MODEL,
            max_tokens=16000,
            system=SYSTEM,
            messages=[{"role": "user", "content": prompt}],
            output_config={"effort": "medium"},
            output_format=output,
            # 안전 분류기가 거절하면 서버가 대체 모델로 다시 시도한다.
            betas=["server-side-fallback-2026-07-01"],
            fallbacks="default",
        )
    except ValidationError as e:
        raise GenerationError("응답이 형식에 맞지 않아요. 다시 실행해 주세요.") from e
    except anthropic.AuthenticationError as e:
        raise GenerationError("API 키가 올바르지 않아요. .env 파일을 확인하세요.") from e
    except anthropic.RateLimitError as e:
        raise GenerationError("사용량 한도에 걸렸어요. 잠시 뒤 다시 시도하세요.") from e
    except anthropic.APIStatusError as e:
        raise GenerationError(f"Claude API 오류 ({e.status_code}): {e.message}") from e
    except anthropic.APIConnectionError as e:
        raise GenerationError("Claude API에 연결할 수 없어요. 인터넷을 확인하세요.") from e
    except (anthropic.AnthropicError, TypeError) as e:
        # 인증 정보가 전혀 없으면 SDK가 요청을 보내기 전에 실패한다.
        raise GenerationError(
            f"API 호출을 준비하지 못했어요. .env의 ANTHROPIC_API_KEY를 확인하세요. ({e})"
        ) from e

    if response.stop_reason != "end_turn" or response.parsed_output is None:
        raise GenerationError(f"결과를 받지 못했어요 (사유: {response.stop_reason}).")
    return response.parsed_output


def generate_post(topic: str, client=None) -> Post:
    post = _ask(f"다음 주제로 인스타그램 카드뉴스를 만들어 주세요.\n주제: {topic}", Post, client)
    if not post.slides:
        raise GenerationError("카드가 비어 있어요. 다시 실행해 주세요.")
    if len(post.full_caption()) > MAX_CAPTION:
        raise GenerationError(f"캡션이 {MAX_CAPTION}자를 넘었어요. 다시 실행해 주세요.")
    return post


def suggest_topics(count: int, used: list[str], client=None) -> list[str]:
    prompt = f"요리 이론 게시물 주제를 {count}개 제안해 주세요. 서로 다른 분야에서 골라 주세요."
    if used:
        prompt += "\n이미 다룬 주제이니 겹치지 않게 해 주세요:\n" + "\n".join(f"- {t}" for t in used)
    return _ask(prompt, Ideas, client).topics
