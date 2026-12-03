import time

from PIL import ImageDraw

from game.session import GameSession
from hardware.controls import Controls
from hardware.display import LcdDisplay

from ui.fonts import draw_text
from ui.renderer import draw_cooking_controls, render_game


INGREDIENTS = ("물", "면", "스프")


def main():
    selected = 0        # 재료 번호
    selected_pot = 0

    serving = False
    discarding = False

    lcd = LcdDisplay()
    try:
        controls = Controls()
        try:
            game = GameSession(time.monotonic())

            while True:
                now = time.monotonic()
                game.update(now)
                
                pressed = controls.read_pressed()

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
                        elif "a" in pressed:
                            game.serve(now, selected_pot)
                            serving = False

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
                            if selected == 0:
                                pot.add_water()
                            elif selected == 1:
                                pot.add_noodles(now)
                            else:
                                pot.add_soup(now)

                        # b 누를 경우 서빙 활성화
                        elif "b" in pressed and pot.state(now) == "ready": # ready 상태인 pot만 서빙할 수 있음
                            serving = True
                        # center 누를 경우 비우기 활성화
                        elif "center" in pressed and pot.state(now) != "empty":
                            discarding = True

                image = render_game(game, now, selected_pot)
                draw = ImageDraw.Draw(image)

                # 더 처리할 주문이 없는 경우
                if not game.order_pending:
                    if game.customer.status == "left":
                        message = "손님이 떠났어요"
                    else:
                        message = "주문 처리 완료!"
                    
                    draw_text(draw, (12, 187), message)

                elif discarding:
                    draw_text(
                        draw,
                        (12, 175),
                        f"냄비 {selected_pot + 1} 비우기 (-500원)\n"
                        "A: 확인  중앙: 취소",
                    )
                    
                elif serving:
                    draw_text(draw, (12, 187), "A: 확인  center: 돌아가기")
                else:
                    draw_cooking_controls(image, INGREDIENTS[selected])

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