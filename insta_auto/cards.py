"""게시물을 인스타그램 캐러셀용 이미지(1080x1350 JPEG)로 그린다."""

import os
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from .content import Post

W, H = 1080, 1350
MARGIN = 100
BG, INK, MUTED, ACCENT = "#FBF6EC", "#2B2420", "#7A6C60", "#C2452D"

FONTS = {
    "FONT_REGULAR": [
        "C:/Windows/Fonts/malgun.ttf",
        "/System/Library/Fonts/AppleSDGothicNeo.ttc",
        "/usr/share/fonts/truetype/nanum/NanumGothic.ttf",
    ],
    "FONT_BOLD": [
        "C:/Windows/Fonts/malgunbd.ttf",
        "/System/Library/Fonts/AppleSDGothicNeo.ttc",
        "/usr/share/fonts/truetype/nanum/NanumGothicBold.ttf",
    ],
}


class CardError(RuntimeError):
    """사용자에게 그대로 보여 줄 수 있는 이미지 생성 실패 메시지."""


def _font(kind: str, size: int) -> ImageFont.FreeTypeFont:
    custom = os.environ.get(kind)
    for path in [custom] if custom else FONTS[kind]:
        if Path(path).is_file():
            return ImageFont.truetype(path, size)
    raise CardError(f"한글 글꼴을 찾지 못했어요. .env의 {kind}에 글꼴 파일 경로를 적어 주세요.")


def wrap(text: str, font, width: int) -> list[str]:
    """띄어쓰기 단위로 줄을 바꾸고, 한 줄보다 긴 단어만 글자 단위로 자른다."""
    lines = []
    for paragraph in text.splitlines():
        line = ""
        for word in paragraph.split():
            candidate = f"{line} {word}".strip()
            if font.getlength(candidate) <= width:
                line = candidate
                continue
            if line:
                lines.append(line)
            line = ""
            for char in word:
                if line and font.getlength(line + char) > width:
                    lines.append(line)
                    line = ""
                line += char
        lines.append(line)
    return lines


def _text(draw, text, y, kind, size, color, max_height) -> int:
    """max_height에 들어갈 때까지 글자를 줄여 그리고, 끝난 y 좌표를 돌려준다."""
    while True:
        font = _font(kind, size)
        lines = wrap(text, font, W - 2 * MARGIN)
        step = int(size * 1.5)
        if len(lines) * step <= max_height:
            break
        size -= 2
        if size < 28:
            raise CardError(f"글이 너무 길어 카드에 들어가지 않아요: {text[:30]}...")
    for line in lines:
        draw.text((MARGIN, y), line, font=font, fill=color)
        y += step
    return y


def _card(number: int, total: int, handle: str):
    image = Image.new("RGB", (W, H), BG)
    draw = ImageDraw.Draw(image)
    small = _font("FONT_REGULAR", 32)
    draw.text((MARGIN, H - 110), handle, font=small, fill=MUTED)
    draw.text((W - MARGIN, H - 110), f"{number} / {total}", font=small, fill=MUTED, anchor="ra")
    return image, draw


def render(post: Post, folder: Path, handle: str = "") -> list[Path]:
    total = len(post.slides) + 1

    cover, draw = _card(1, total, handle)
    draw.rectangle((MARGIN, 380, MARGIN + 90, 392), fill=ACCENT)
    y = _text(draw, post.title, 430, "FONT_BOLD", 92, INK, 420)
    _text(draw, post.hook, y + 30, "FONT_REGULAR", 46, MUTED, 280)
    images = [cover]

    for i, slide in enumerate(post.slides, start=2):
        image, draw = _card(i, total, handle)
        draw.rectangle((MARGIN, 240, MARGIN + 90, 252), fill=ACCENT)
        y = _text(draw, slide.heading, 290, "FONT_BOLD", 80, INK, 250)
        _text(draw, slide.body, y + 40, "FONT_REGULAR", 60, INK, H - 180 - (y + 40))
        images.append(image)

    # 모두 그린 뒤에 저장해서, 중간에 실패해도 기존 이미지가 반쯤 바뀌지 않게 한다.
    for old in folder.glob("card_*.jpg"):
        old.unlink()
    paths = []
    for i, image in enumerate(images, start=1):
        path = folder / f"card_{i:02d}.jpg"
        image.save(path, quality=95)
        paths.append(path)
    return paths
