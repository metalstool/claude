import json
from types import SimpleNamespace

import pytest
from PIL import Image

from insta_auto import cards, content, store
from insta_auto.content import GenerationError, Post, Slide


@pytest.fixture
def post():
    return Post(
        title="마이야르 반응, 맛의 시작",
        hook="고기를 구우면 왜 갈색이 되고 맛있어질까요?",
        slides=[
            Slide(heading="갈색이 곧 풍미", body="아미노산과 당이 열을 만나 수많은 향 성분을 만들어요. " * 3),
            Slide(heading="물기가 방해꾼", body="표면에 물이 있으면 온도가 잘 오르지 않아요. 굽기 전에 닦아 주세요."),
        ],
        caption="오늘은 마이야르 반응 이야기예요.",
        hashtags=["요리이론", "#마이야르 반응"],
        fact_checks=[],
    )


def fake_client(parsed, stop_reason="end_turn"):
    calls = []

    def parse(**kwargs):
        calls.append(kwargs)
        return SimpleNamespace(stop_reason=stop_reason, parsed_output=parsed)

    client = SimpleNamespace(beta=SimpleNamespace(messages=SimpleNamespace(parse=parse)))
    return client, calls


def test_hashtags_are_normalized(post):
    assert post.full_caption().endswith("\n\n#요리이론 #마이야르반응")


def test_generate_post(post):
    client, calls = fake_client(post)
    assert content.generate_post("마이야르", client) == post
    assert "마이야르" in calls[0]["messages"][0]["content"]


def test_unusable_responses_raise(post):
    with pytest.raises(GenerationError, match="refusal"):
        content.generate_post("x", fake_client(None, "refusal")[0])
    long = post.model_copy(update={"caption": "가" * 2200})
    with pytest.raises(GenerationError, match="2200"):
        content.generate_post("x", fake_client(long)[0])


def test_used_topics_are_sent():
    client, calls = fake_client(content.Ideas(topics=["유화"]))
    assert content.suggest_topics(1, ["삼투압"], client) == ["유화"]
    assert "삼투압" in calls[0]["messages"][0]["content"]


def test_store_round_trip_with_bom(post, tmp_path):
    folder = store.create('고기: 왜 "갈색"?/', post, tmp_path)
    path = folder / "post.json"
    path.write_text(path.read_text(encoding="utf-8"), encoding="utf-8-sig")
    assert store.load(folder) == ('고기: 왜 "갈색"?/', post)
    assert store.folders(tmp_path) == [folder]
    assert json.loads(path.read_text(encoding="utf-8-sig"))["post"]["title"] == post.title


def test_render_replaces_old_cards(post, tmp_path):
    (tmp_path / "card_09.jpg").write_bytes(b"old")
    paths = cards.render(post, tmp_path, "@cook")
    assert sorted(tmp_path.glob("card_*.jpg")) == paths
    assert len(paths) == 3
    assert Image.open(paths[0]).size == (1080, 1350)


def test_too_long_text_keeps_old_cards(post, tmp_path):
    (tmp_path / "card_01.jpg").write_bytes(b"old")
    post.slides[0].body = "가" * 5000
    with pytest.raises(cards.CardError):
        cards.render(post, tmp_path)
    assert (tmp_path / "card_01.jpg").read_bytes() == b"old"


def test_wrap_splits_long_words():
    font = cards._font("FONT_REGULAR", 40)
    lines = cards.wrap("짧은 " + "긴" * 100, font, 400)
    assert "".join(lines).count("긴") == 100
    assert all(font.getlength(line) <= 400 for line in lines)
