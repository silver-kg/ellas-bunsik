import time

from PIL import ImageDraw

from game.session import GameSession, DIFFICULTY_SETTINGS
from game.records import update_record

from hardware.controls import Controls
from hardware.display import LcdDisplay

from ui.fonts import draw_text
from ui.renderer import draw_cooking_controls, draw_footer_message, render_game, render_start, render_instructions,render_result


INGREDIENTS = ("물", "면", "스프", "계란", "치즈")
DIFFICULTIES = tuple(DIFFICULTY_SETTINGS)


def main():
    selected = 0        # 재료 번호
    selected_pot = 0

    serving = False

    selected_customer = 0       # 손님 자리 번호
    serving_customer = None     # 손님 객체

    discarding = False
    
    feedback = ""
    feedback_until = 0.0

    lcd = LcdDisplay()
    try:
        controls = Controls()
        try:
            game = None
            showing_result = False
            showing_instructions = False
            difficulty_index = DIFFICULTIES.index("보통")
            lcd.show(render_start(DIFFICULTIES[difficulty_index]))

            while True:
                now = time.monotonic()
                pressed = controls.read_pressed()

                # 'a' 누르면 시작!
                if game is None:
                    if "a" in pressed:
                        game = GameSession(now, DIFFICULTIES[difficulty_index])
                        showing_instructions = False

                    elif showing_instructions:
                        if "center" in pressed:
                            showing_instructions = False
                            lcd.show(render_start(DIFFICULTIES[difficulty_index]))

                    elif "b" in pressed:
                        showing_instructions = True
                        lcd.show(render_instructions())

                    elif "up" in pressed or "down" in pressed:
                        step = -1 if "up" in pressed else 1
                        difficulty_index = (difficulty_index + step) % len(DIFFICULTIES)
                        lcd.show(render_start(DIFFICULTIES[difficulty_index]))

                    time.sleep(0.05)
                    continue

                # is_finished일 경우 -> result 화면 출력
                if game.is_finished(now):
                    if not showing_result:
                        best_score, is_new_record = update_record(game.difficulty, game.sales)
                        lcd.show(render_result(game, best_score, is_new_record))
                        showing_result = True
                        
                    elif "a" in pressed:
                        game = GameSession(now, DIFFICULTIES[difficulty_index])

                        selected = 0
                        selected_pot = 0
                        selected_customer = 0
                        serving = False
                        serving_customer = None
                        discarding = False
                        feedback = ""
                        feedback_until = 0.0
                        showing_result = False

                    time.sleep(0.05)
                    continue

                game.update(now)

                # TODO
                if serving and game.customers[selected_customer] is not serving_customer:
                    serving = False
                    serving_customer = None
                    pressed = set()

                # 처리할 주문이 남아 있는 경우
                if game.order_pending:
                    # 냄비 비우기 활성화 된 경우
                    if discarding:
                        if "center" in pressed:
                            discarding = False
                        elif "a" in pressed:
                            game.discard_pot(now, selected_pot)
                            discarding = False

                    # 서빙 활성화 된 경우
                    elif serving:
                        if "center" in pressed:
                            serving = False
                            serving_customer = None
                        elif "a" in pressed:
                            served = game.serve(now, selected_pot, selected_customer, serving_customer)

                            if not served:
                                if game.pots[selected_pot].state(now) == "ready":
                                    feedback = "주문과 토핑이 달라요"
                                else:
                                    feedback = "서빙할 수 없는 라면이에요"
                                feedback_until = now + 2.0
                            serving = False
                            serving_customer = None
                            
                        # 좌우 이동 - 손님 선택
                        elif "left" in pressed or "right" in pressed:
                            occupied = [
                                index
                                for index, customer in enumerate(game.customers)
                                if customer is not None     # 손님이 없으면 건너뜀
                            ]
                            current = occupied.index(selected_customer)     # 현재 손님 o 자리
                            step =-1 if "left" in pressed else 1
                            selected_customer = occupied[(current + step)%len(occupied)]
                            serving_customer = game.customers[selected_customer]

                    # 서빙 비활성화 된 경우
                    else:
                        # 냄비 선택
                        if "left" in pressed:
                            selected_pot = (selected_pot -1)%len(game.pots)
                        if "right" in pressed:
                            selected_pot = (selected_pot +1)%len(game.pots)

                        # 재료 조작
                        if "up" in pressed:
                            selected = (selected - 1) % len(INGREDIENTS)
                        elif "down" in pressed:
                            selected = (selected + 1) % len(INGREDIENTS)

                        # 선택된 냄비
                        pot= game.pots[selected_pot]

                        # selected에 따라 재료 넣기
                        if "a" in pressed:
                            ingredient = INGREDIENTS[selected]

                            if ingredient == "물":
                                pot.add_water()
                            elif ingredient == "면":
                                pot.add_noodles(now)
                            elif ingredient == "스프":
                                pot.add_soup(now)
                            else:
                                pot.add_topping(ingredient, now)

                        # b 누를 경우 서빙 활성화
                        elif "b" in pressed and pot.state(now) == "ready": # ready 상태인 pot만 서빙할 수 있음
                            selected_customer = next(
                                index
                                for index, customer in enumerate(game.customers)
                                if customer is not None     # 빈 자리 건너뜀
                            )
                            serving_customer = game.customers[selected_customer]
                            serving = True

                        # center 누를 경우 비우기 활성화
                        elif "center" in pressed and pot.state(now) != "empty":
                            discarding = True

                image = render_game(game, now, selected_pot, selected_customer if serving else None)

                # 더 처리할 주문이 없는 경우
                if not game.order_pending:
                    draw_footer_message(image, "다음 손님을 기다리는 중")

                elif discarding:
                    draw_footer_message(
                        image,
                        f"냄비 {selected_pot + 1} 비우기 (-500원)"
                        "A: 확인  center: 취소",
                    )
                    
                elif serving:
                    draw_footer_message(image, "좌/우: 손님 선택\nA: 확인  center: 돌아가기")
                elif now < feedback_until:
                    draw_footer_message(image, feedback)
                else:
                    draw_cooking_controls(image, INGREDIENTS[selected], INGREDIENTS)

                # 화면 보여주기
                lcd.show(image)
                time.sleep(0.05)
        finally:
            controls.close()
    except KeyboardInterrupt:
        pass
    finally:
        lcd.close()


if __name__ == "__main__":
    main()