from PIL import Image, ImageDraw

from math import ceil
from pathlib import Path

from game.pot import BURN_SECONS, COOK_SECONDS

from .fonts import draw_text, BODY_FONT

# assets/sprites 찾기
SPRITE_DIR = Path(__file__).resolve().parent.parent / "assets" / "sprites"

# 냄비 상태 - png 연결
POT_SPRITE_NAMES = {
    "empty": "pot_empty",
    "water_only": "pot_water",
    "needs_soup": "pot_noodles",
    "incomplete": "pot_noodles",
    "cooking": "pot_ramen",
    "ready": "pot_ramen",
    "burnt": "pot_burnt",
}

# 토핑 - png 연결
TOPPING_SPRITE_NAMES = {
    "계란": "topping_egg",
    "치즈": "topping_cheese",
}

# 손님 - png 연결
CUSTOMER_SPRITE_NAMES = ("customer_01", "customer_02", "customer_03")

SPRITES = {}
sprite_names = (
    set(POT_SPRITE_NAMES.values())
    | set(TOPPING_SPRITE_NAMES.values())
    | set(CUSTOMER_SPRITE_NAMES)
)

for name in sprite_names:
    with Image.open(SPRITE_DIR / f"{name}.png") as source:
        SPRITES[name] = source.convert("RGBA")

# 냄비 내부 상태 message
POT_STATE_LABELS = {
    "empty": "물을 넣으세요",
    "water_only": "면을 넣으세요",
    "needs_soup": "스프를 넣으세요",
    "incomplete": "스프 투입 시간 초과",
    "cooking": "끓이는 중",
    "ready": "조리 완료",
    "burnt": "라면이 탔어요",
}

# 냄비 label 전환
POT_CARD_LABELS = {
    **POT_STATE_LABELS,
    "empty": "물 넣기",
    "water_only": "면 넣기",
    "needs_soup": "스프 넣기",
    "incomplete": "시간 초과",
    "burnt": "탔어요",
}

# font 크기 (재료, 조작키)
INGREDIENT_FONT = BODY_FONT.font_variant(size=18)
KEY_FONT = BODY_FONT.font_variant(size=12)

def render_game(game, now, selected_pot = 0, selected_customer = None):
    # 현재 게임 상태 표시
    image = Image.new("RGB", (240, 240), "#231A26")
    draw = ImageDraw.Draw(image)

    # 색상 지정
    cream = "#FFF0D9"
    muted = "#D9BEC7"
    accent = "#FFD36E"

    # 손님 상태 표시
    draw.rectangle((0, 0, 239, 26), fill="#88494D")
    draw.text((10, 13), f"매출: {game.sales:,}원",
        font=BODY_FONT, fill=cream, anchor="lm"
    )

    shop_seconds = ceil(game.remaining_time(now))
    draw.text((230, 13), f"영업 {shop_seconds}초",
        font=BODY_FONT, fill=cream, anchor="rm",
    )


    # 손님 그리기
    for index, customer in enumerate(game.customers):
        x = 6 + index * 78
        center_x = x + 36
        is_selected = index == selected_customer

        draw.rounded_rectangle(
            (x, 33, x + 71, 101),
            radius=7,
            fill="#513646" if is_selected else "#332635",
            outline=accent if is_selected else "#4A3748",
            width=2 if is_selected else 1,
        )

        # 빈 자리 그리기
        if customer is None:
            draw.text(
                (center_x, 67),
                "빈자리",
                font=KEY_FONT,
                fill=muted,
                anchor="mm"
            )
            continue

        # 자리 번호에 맞는 얼굴
        # TODO: 자리 번호가 아니라 랜덤이면 좋을듯
        portrait = SPRITES[CUSTOMER_SPRITE_NAMES[index]]
        image.paste(portrait, (center_x - 16, 38), portrait)
        order = customer.order_name.removesuffix(" 라면")
        draw.text(
            (center_x, 79), order,
            font=BODY_FONT, fill=cream, anchor="mm",
        )

        # 남은 시간 게이지 바 -> 직관적
        remaining = customer.remaining_time(now)
        ratio = remaining / customer.patience_seconds
        bar_width = round(54 * max(0.0, min(1.0, ratio)))
        urgent = remaining <= 5

        draw.rectangle((x + 9, 92, x + 62, 95), fill="#614B5D")
        if bar_width:
            draw.rectangle(
                (x + 9, 92, x + 8 + bar_width, 95),
                fill="#F58279" if urgent else "#A7C895",
            )

    # 냄비 그리기
    for index, pot in enumerate(game.pots):
        x = 6 + index * 78
        center_x = x + 36
        state = pot.state(now)

        if index == selected_pot:
            draw.rounded_rectangle(
                (x, 108, x + 71, 196),
                radius=8,
                fill="#3B2938",
                outline=accent if selected_customer is None else "#85667B",
                width=2 if selected_customer is None else 1,
            )

        # 냄비 상태에 맞는 PNG
        sprite = SPRITES[POT_SPRITE_NAMES[state]]
        image.paste(sprite, (center_x -30, 118), sprite)

        # 토핑 얹기
        if state in ("cooking", "ready"):
            for topping, offset in (("계란", -16), ("치즈", 0)):
                if topping in pot.toppings:
                    icon = SPRITES[TOPPING_SPRITE_NAMES[topping]]
                    image.paste(icon, (center_x + offset, 128), icon)

        color = {
            "ready": "#C4E5A0",
            "burnt": "#FFB4A2",
            "incomplete": "#FFB4A2",
        }.get(state, cream)
        draw.text(
            (center_x, 175), POT_CARD_LABELS[state],
            font=KEY_FONT, fill=color, anchor="mm",
        )

        # 냄비 게이지
        if state in ("needs_soup", "cooking", "ready"):
            elapsed = now - pot.noodle_added_at

            if state == "ready":
                # 완성 ~ 타기 전
                ratio = (BURN_SECONS - elapsed) / (BURN_SECONS - COOK_SECONDS)
                bar_color = "#A7C895"
            else:
                # 면 넣은 후
                ratio = elapsed / COOK_SECONDS
                bar_color = accent

            bar_width = round(54 * max(0.0, min(1.0, ratio)))
            draw.rectangle((x + 9, 187, x + 62, 190), fill="#614B5D")

            if bar_width:
                draw.rectangle(
                    (x + 9, 187, x + 8 + bar_width, 190),
                    fill=bar_color,
                )


    draw.rectangle((0, 203, 239, 239), fill="#FFF1DC")
    return image

# 하단 조작법 표기
def draw_cooking_controls(image, ingredient):
    draw = ImageDraw.Draw(image)
    margin = 8
    key_gap = 3
    y = image.height - 20
    ink = "#30251f"

    # 폭 -> 가장 긴 재료 기준
    ingredient_width = max(
        draw.textlength(f"재료: {name}", font=INGREDIENT_FONT)
        for name in ("물", "면", "스프", "계란", "치즈")
    )

    controls = (("A:", "넣기"), ("B:", "서빙"), ("center:", "비우기"))
    control_sizes = []

    for key, action in controls:
        key_width = draw.textlength(key, font=KEY_FONT)
        action_width = draw.textlength(action, font=BODY_FONT)
        control_sizes.append((key_width, key_width + key_gap + action_width))

    # (전체 가능 - 재료 폭) / 제어 개수 = 제어 당 폭
    available_width = image.width - 2 * margin
    used_width = ingredient_width + sum(width for _, width in control_sizes)
    gap = (available_width - used_width) / len(controls)

    draw.rounded_rectangle(
        (margin - 4, y - 11, margin + ingredient_width + 3, y + 11),
        radius=5,
        fill="#FFD89A",
    )
    draw.text(
        (margin, y),
        f"재료: {ingredient}",
        font=INGREDIENT_FONT,
        fill=ink,
        anchor="lm",
    )

    x = margin + ingredient_width + gap
    for (key, action), (key_width, control_width) in zip(controls, control_sizes):
        draw.text((x, y), key, font=KEY_FONT, fill=ink, anchor="lm")
        draw.text(
            (x + key_width + key_gap, y),
            action,
            font=BODY_FONT,
            fill=ink,
            anchor="lm",
        )
        x += control_width + gap

# 시작 화면
def render_start():
    image = Image.new("RGB", (240, 240), "#fff1dc")
    draw = ImageDraw.Draw(image)

    draw.rounded_rectangle((24, 42, 215, 117), radius=12, fill="#3d3029")
    draw.text(
        (120, 80), "엘라 분식",
        font=INGREDIENT_FONT, fill="#fff1dc", anchor="mm",
    )

    draw.rounded_rectangle((56, 153, 183, 190), radius=8, fill="#FFD89A")
    draw.text(
        (120, 172), "A  게임 시작",
        font=BODY_FONT, fill="#30251f", anchor="mm",
    )

    return image

# 결과 화면
def render_result(game):
    image = Image.new("RGB", (240, 240), "#fff1dc")
    draw = ImageDraw.Draw(image)
    center_x = image.width // 2
    ink = "#30251f"

    draw.text(
        (center_x, 32), "영업 종료",
        font=INGREDIENT_FONT, fill=ink, anchor="mm",
    )

    draw.rounded_rectangle(
        (24, 56, 216, 123), radius=12, fill="#3d3029",
    )
    draw.text(
        (center_x, 75), "최종 정산",
        font=BODY_FONT, fill="#ffe5be", anchor="mm",
    )
    draw.text(
        (center_x, 101), f"{game.sales:,}원",
        font=INGREDIENT_FONT, fill="white", anchor="mm",
    )

    # 기록 표시
    stats = (
        ("서빙", game.served_count),
        ("손님 이탈", game.left_count),
        ("폐기", game.discarded_count),
    )
    cell_width = image.width / len(stats)

    for index, (label, count) in enumerate(stats):
        x = (index + 0.5) * cell_width
        draw.text((x, 151), label, font=BODY_FONT, fill=ink, anchor="mm")
        draw.text((x, 175), f"{count}건", font=INGREDIENT_FONT, fill=ink, anchor="mm")

    draw.text(
        (center_x, 218), "A: 다시 시작",
        font=BODY_FONT, fill=ink, anchor="mm",
    )

    return image