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

POT_CARD_LABELS = {
    **POT_STATE_LABELS,
    "empty": "물 넣기",
    "water_only": "면 넣기",
    "needs_soup": "스프 넣기",
    "incomplete": "시간 초과",
    "burnt": "탔어요",
}


def render_game(game, now, selected_pot = 0):
    image = Image.new("RGB", (240, 240), "#fff1dc")
    draw = ImageDraw.Draw(image)

    order = "기본 라면" if game.order_pending else "서빙 완료"

    draw_text(draw, (12, 12), f"주문: {order}")
    draw_text(draw, (12, 32), f"매출: {game.sales:,}원")

    for index, pot in enumerate(game.pots):
        x=6+index*78
        selected = index == selected_pot

        draw.rounded_rectangle(
            (x, 75, x+71, 160),
            fill="#3d3029",
            outline="#ffb54a" if selected else "#3d3029",
            width=3 if selected else 1,
        )

        draw_text(draw, (x+7, 91), f"냄비 {index+1}", fill="white")
        pot_label = POT_CARD_LABELS[pot.state(now)]
        draw_text(draw, (x+7, 121), pot_label, fill="white")

    return image