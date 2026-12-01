import board
import digitalio


class Controls:
    def __init__(self):
        mapping = {
            "up": board.D17,
            "down": board.D22,
            "left": board.D27,
            "right": board.D23,
            "a": board.D5,
            "b": board.D6,
            "center": board.D4,
        }

        self.buttons = {}
        self.previous = set()

        for name, pin in mapping.items():
            button = digitalio.DigitalInOut(pin)
            button.switch_to_input(pull=digitalio.Pull.UP)
            self.buttons[name] = button

    def read_pressed(self):
        held = {name for name, button in self.buttons.items() if not button.value}
        pressed = held - self.previous
        self.previous = held
        return pressed

    def close(self):
        for button in self.buttons.values():
            button.deinit()