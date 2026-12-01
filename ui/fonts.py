from pathlib import Path

from PIL import ImageFont


PROJECT_ROOT = Path(__file__).resolve().parent.parent
FONT_PATH = PROJECT_ROOT / "assets" / "fonts" / "Ownglyph.ttf"

BODY_FONT = ImageFont.truetype(str(FONT_PATH), 14)
TITLE_FONT = ImageFont.truetype(str(FONT_PATH), 20)


def draw_text(draw, position, text, *, fill="#30251f", font=BODY_FONT):
    draw.multiline_text(position, text, fill=fill, font=font, spacing=3)