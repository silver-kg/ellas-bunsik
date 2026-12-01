from PIL import Image, ImageDraw


def render_game(game, now):
    image = Image.new("RGB", (240, 240), "#fff1dc")
    draw = ImageDraw.Draw(image)

    order = "Basic ramen" if game.order_pending else "Order served"
    pot_state = game.pot.state(now)

    draw.text((12, 12), f"Order: {order}", fill="#30251f")
    draw.text((12, 32), f"Sales: {game.sales:,} KRW", fill="#30251f")

    draw.rounded_rectangle(
        (35, 75, 205, 175),
        radius=12,
        fill="#3d3029",
    )
    draw.text((50, 95), "POT 1", fill="white")
    draw.text((50, 125), f"State: {pot_state}", fill="white")

    return image