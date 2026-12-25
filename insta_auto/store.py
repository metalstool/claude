"""게시물 폴더(posts/<날짜-시각_주제>/)를 읽고 쓴다."""

import json
import re
from datetime import datetime
from pathlib import Path

from .content import Post

POSTS = Path(__file__).resolve().parent.parent / "posts"


def create(topic: str, post: Post, root: Path = POSTS) -> Path:
    slug = re.sub(r"[^\w]+", "-", topic).strip("-_")[:30] or "post"
    folder = root / f"{datetime.now():%Y%m%d-%H%M%S}_{slug}"
    folder.mkdir(parents=True)
    data = {"topic": topic, "post": post.model_dump()}
    (folder / "post.json").write_text(
        json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    write_caption(folder, post)
    return folder


def write_caption(folder: Path, post: Post) -> None:
    (folder / "caption.txt").write_text(post.full_caption(), encoding="utf-8")


def load(folder: Path) -> tuple[str, Post]:
    # 메모장이 BOM을 붙여 저장해도 읽을 수 있게 utf-8-sig를 쓴다.
    data = json.loads((folder / "post.json").read_text(encoding="utf-8-sig"))
    return data["topic"], Post.model_validate(data["post"])


def folders(root: Path = POSTS) -> list[Path]:
    return sorted(p.parent for p in root.glob("*/post.json"))


def topics(root: Path = POSTS) -> list[str]:
    return [load(f)[0] for f in folders(root)]
