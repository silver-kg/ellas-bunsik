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

for name in set(POT_SPRITE_NAMES.values()):
    SPRITES[name] = SPRITES[name].resize((68, 54), Image.Resampling.NEAREST)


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
KEY_FONT = BODY_FONT.font_variant(size=15)

def render_game(game, now, selected_pot = 0, selected_customer = None):
    # 현재 게임 상태 표시
    image = Image.new("RGB", (240, 240), "#352530")
    draw = ImageDraw.Draw(image)

    # 색상 지정
    cream = "#FFF0D9"
    muted = "#D9BEC7"
    accent = "#FFD36E"

    # 손님 상태 표시
    draw.rectangle((0, 0, 239, 23), fill="#9F5055")
    draw.text((8, 12), f"매출: {game.sales:,}원",
        font=BODY_FONT, fill=cream, anchor="lm"
    )

    shop_seconds = ceil(game.remaining_time(now))
    draw.text((232, 12), f"영업 {shop_seconds}초",
        font=BODY_FONT, fill=cream, anchor="rm",
    )


    # 손님 그리기
    for index, customer in enumerate(game.customers):
        x = 6 + index * 78
        center_x = x + 36
        is_selected = index == selected_customer

        draw.rounded_rectangle(
            (x, 28, x + 71, 91),
            radius=7,
            fill="#654757" if is_selected else "#593B49",
            outline=accent if is_selected else "#8E616C",
            width=2 if is_selected else 1,
        )

        # 빈 자리 그리기
        if customer is None:
            draw.text(
                (center_x, 60),
                "빈자리",
                font=KEY_FONT,
                fill=muted,
                anchor="mm"
            )
            continue

        # 자리 번호에 맞는 얼굴
        # TODO: 자리 번호가 아니라 랜덤이면 좋을듯
        portrait = SPRITES[CUSTOMER_SPRITE_NAMES[index]]
        image.paste(portrait, (center_x - 16, 32), portrait)
        order = customer.order_name.removesuffix(" 라면")
        draw.text(
            (center_x, 72), order,
            font=BODY_FONT, fill=cream, anchor="mm",
        )

        # 남은 시간 게이지 바 -> 직관적
        remaining = customer.remaining_time(now)
        ratio = remaining / customer.patience_seconds
        bar_width = round(54 * max(0.0, min(1.0, ratio)))
        urgent = remaining <= 5

        draw.rectangle((x + 9, 82, x + 62, 85), fill="#614B5D")
        if bar_width:
            draw.rectangle(
                (x + 9, 82, x + 8 + bar_width, 85),
                fill="#F58279" if urgent else "#A7C895",
            )

    # 냄비 그리기
    for index, pot in enumerate(game.pots):
        x = 6 + index * 78
        center_x = x + 36
        state = pot.state(now)

        if index == selected_pot:
            draw.rounded_rectangle(
                (x, 97, x + 71, 181),
                radius=8,
                fill="#59404B",
                outline=accent if selected_customer is None else "#85667B",
                width=2 if selected_customer is None else 1,
            )

        # 냄비 상태에 맞는 PNG
        sprite = SPRITES[POT_SPRITE_NAMES[state]]
        image.paste(sprite, (center_x -sprite.width // 2, 101), sprite)

        # 토핑 얹기
        if state in ("cooking", "ready"):
            for topping, offset in (("계란", -16), ("치즈", 0)):
                if topping in pot.toppings:
                    icon = SPRITES[TOPPING_SPRITE_NAMES[topping]]
                    image.paste(icon, (center_x + offset, 114), icon)

        color = {
            "ready": "#C4E5A0",
            "burnt": "#FFB4A2",
            "incomplete": "#FFB4A2",
        }.get(state, cream)
        draw.text(
            (center_x, 164), POT_CARD_LABELS[state],
            font=KEY_FONT, fill=color, anchor="mm",
        )

        # 냄비 게이지
        if state in ("needs_soup", "cooking", "ready"):
            elapsed = now - pot.noodle_added_at

            if state == "ready":
                # 완성 ~ 타기 전
                serving_window = pot.burn_seconds - pot.cook_seconds
                ratio = (pot.burn_seconds - elapsed) / serving_window
                bar_color = "#A7C895"
            else:
                # 면 넣은 후
                ratio = elapsed / pot.cook_seconds
                bar_color = accent

            bar_width = round(54 * max(0.0, min(1.0, ratio)))
            draw.rectangle((x + 9, 174, x + 62, 177), fill="#614B5D")

            if bar_width:
                draw.rectangle(
                    (x + 9, 174, x + 8 + bar_width, 177),
                    fill=bar_color,
                )


    draw.line((6, 189, image.width - 7, 189), fill="#79545F")
    return image

# 하단 조작법 표기
def draw_cooking_controls(
    image,
    ingredient,
    ingredients=("물", "면", "스프", "계란", "치즈"),
):
    draw = ImageDraw.Draw(image)
    recipe_font = INGREDIENT_FONT.font_variant(size=16)

    recipe_width = max(
        draw.textlength(f"‹ {name} ›", font=recipe_font)
        for name in ingredients
    )
    actions = ("A: 넣기", "B: 서빙")
    widths = [draw.textlength(action, font=KEY_FONT) for action in actions]

    gap = 14
    row_width = recipe_width + sum(widths) + gap * len(actions)
    x = (image.width - row_width) / 2

    draw.text(
        (x, 204), f"‹ {ingredient} ›",
        font=recipe_font, fill="#FFD36E", anchor="lm",
    )
    x += recipe_width + gap

    for action, width in zip(actions, widths):
        draw.text(
            (x, 204), action,
            font=KEY_FONT, fill="#FFF0D9", anchor="lm",
        )
        x += width + gap

    draw.text(
        (image.width // 2, 226), "상/하: 재료 선택 · center: 비우기",
        font=KEY_FONT, fill="#E9CAD0", anchor="mm",
    )

# 하단 메세지
def draw_footer_message(image, message, detail=None):
    draw = ImageDraw.Draw(image)
    center_x = image.width // 2

    draw.text(
        (center_x, 204 if detail else 215), message,
        font=KEY_FONT, fill="#FFF0D9", anchor="mm",
    )

    if detail:
        draw.text(
            (center_x, 226), detail,
            font=KEY_FONT, fill="#FFD36E", anchor="mm",
        )


# 시작 화면
def render_start(difficulty="보통"):
    image = Image.new("RGB", (240, 240), "#352530")
    draw = ImageDraw.Draw(image)
    center_x = image.width // 2
    title_font = BODY_FONT.font_variant(size=26)
    difficulty_font = BODY_FONT.font_variant(size=18)

    draw.text(
        (center_x, 35), "엘라 분식",
        font=title_font, fill="#FFF0D9", anchor="mm",
    )

    pot = SPRITES["pot_ramen"]
    image.paste(pot, (center_x - pot.width // 2, 58), pot)

    draw.line((30, 123, 210, 123), fill="#79545F")
    draw.text(
        (center_x, 145), f"난이도  {difficulty}",
        font=difficulty_font, fill="#FFD36E", anchor="mm",
    )
    draw.text(
        (center_x, 171), "위/아래: 난이도 선택",
        font=BODY_FONT, fill="#E9CAD0", anchor="mm",
    )
    draw.text(
        (center_x, 205), "A 시작 · B 게임 방법",
        font=BODY_FONT, fill="#FFF0D9", anchor="mm",
    )

    return image

# 방법 화면
def render_instructions():
    image = Image.new("RGB", (240, 240), "#352530")
    draw = ImageDraw.Draw(image)

    draw.text(
        (120, 26), "게임 방법",
        font=INGREDIENT_FONT, fill="#FFD36E", anchor="mm",
    )
    draw.line((12, 43, 227, 43), fill="#79545F")

    instructions = (
        ("좌/우", "냄비 선택"),
        ("상/하", "재료 선택"),
        ("A", "선택한 재료 넣기"),
        ("B → A", "손님을 골라 서빙"),
        ("center → A", "선택한 냄비 비우기"),
    )

    for index, (key, action) in enumerate(instructions):
        y = 61 + index * 24
        draw.text(
            (14, y), key,
            font=BODY_FONT, fill="#FFD36E", anchor="lm",
        )
        draw.text(
            (88, y), action,
            font=BODY_FONT, fill="#FFF0D9", anchor="lm",
        )

    draw.line((12, 196, 227, 196), fill="#79545F")
    draw.text(
        (120, 216), "A: 시작 · center: 뒤로",
        font=BODY_FONT, fill="#FFF0D9", anchor="mm",
    )

    return image

# 결과 화면
def render_result(game, best_score=None, is_new_record=False):
    image = Image.new("RGB", (240, 240), "#fff1dc")
    draw = ImageDraw.Draw(image)
    center_x = image.width // 2
    ink = "#30251f"
    gold = "#FFD36E"

    score_font = BODY_FONT.font_variant(size=24)
    small_font = BODY_FONT.font_variant(size=13)

    draw.text(
        (center_x, 32), "영업 종료",
        font=INGREDIENT_FONT, fill=ink, anchor="mm",
    )

    draw.rounded_rectangle(
        (24, 56, 216, 137), radius=12, fill="#3d3029",
    )
    draw.text(
        (center_x, 72), "최종 정산",
        font=BODY_FONT, fill="#ffe5be", anchor="mm",
    )
    draw.text(
        (center_x, 97), f"{game.sales:,}원",
        font=score_font, fill="white", anchor="mm",
    )

    if is_new_record:
        draw.text(
            (center_x, 122), "신기록 달성!",
            font=BODY_FONT, fill=gold, anchor="mm",
        )
    elif best_score is not None:
        draw.text(
            (center_x, 122), f"최고 기록 {best_score:,}원",
            font=small_font, fill="#E9D8CF", anchor="mm",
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