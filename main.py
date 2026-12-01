import time

from PIL import ImageDraw

from game.session import GameSession
from hardware.controls import Controls
from hardware.display import LcdDisplay
from ui.renderer import render_game


INGREDIENTS = ("Water", "Noodles", "Soup")


def main():
    game = GameSession()
    selected = 0        # 재료 번호
    serving = False

    lcd = LcdDisplay()
    try:
        controls = Controls()
        try:
            while True:
                now = time.monotonic()
                pressed = controls.read_pressed()

                # 처리할 주문이 남아 있는 경우
                if game.order_pending:
                    # 서빙 활성화 된 경우
                    if serving:
                        if "center" in pressed:
                            serving = False
                        elif "a" in pressed:
                            game.serve(now)
                            serving = False

                    # 서빙 비활성화 된 경우
                    else:
                        # 재료 조작
                        if "up" in pressed:
                            selected = (selected - 1) % len(INGREDIENTS)
                        elif "down" in pressed:
                            selected = (selected + 1) % len(INGREDIENTS)

                        # selected에 따라 재료 넣기
                        if "a" in pressed:
                            if selected == 0:
                                game.pot.add_water()
                            elif selected == 1:
                                game.pot.add_noodles(now)
                            else:
                                game.pot.add_soup(now)

                        # b 누를 경우 서빙 활성화
                        elif "b" in pressed and game.pot.state(now) == "ready": # ready 상태인 pot만 서빙할 수 있음
                            serving = True

                # 더 처리할 주문이 없는 경우
                if not game.order_pending:
                    hint = "Order served!"
                elif serving:
                    hint = "A: Confirm   Center: Back"
                else:
                    hint = f"Up/Down: {INGREDIENTS[selected]}   A: Add   B: Serve"

                # 화면 구성
                image = render_game(game, now)
                # 화면 그리기
                ImageDraw.Draw(image).text((12, 210), hint, fill="#30251f")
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