from PIL import Image, ImageDraw

from .fonts import draw_text


POT_STATE_LABELS = {
    "empty": "물을 넣으세요",
    "water_only": "면을 넣으세요",
    "needs_soup": "스프를 넣으세요",
    "incomplete": "스프 투입 시간 초과",
    "cooking": "끓이는 중",
    "ready": "조리 완료",
    "burnt": "라면이 탔어요",
}


def render_game(game, now):
    image = Image.new("RGB", (240, 240), "#fff1dc")
    draw = ImageDraw.Draw(image)

    order = "기본 라면" if game.order_pending else "서빙 완료"
    pot_label = POT_STATE_LABELS[game.pot.state(now)]

    draw_text(draw, (12, 12), f"주문: {order}")
    draw_text(draw, (12, 32), f"매출: {game.sales:,}원")

    draw.rounded_rectangle(
        (35, 75, 205, 175),
        radius=12,
        fill="#3d3029",
    )
    draw_text(draw, (50, 95), "냄비 1", fill="white")
    draw_text(draw, (50, 125), pot_label, fill="white")

    return image