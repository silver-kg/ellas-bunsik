import board
import digitalio
from adafruit_rgb_display import st7789


class LcdDisplay:
    def __init__(self):
        self.spi = board.SPI()
        self.cs = digitalio.DigitalInOut(board.CE0)
        self.dc = digitalio.DigitalInOut(board.D25)
        self.reset = digitalio.DigitalInOut(board.D24)
        self.backlight = digitalio.DigitalInOut(board.D26)

        self.display = st7789.ST7789(
            self.spi,
            width=240,
            height=240,
            y_offset=80,
            rotation=180,
            cs=self.cs,
            dc=self.dc,
            rst=self.reset,
            baudrate=24_000_000,
        )
        self.backlight.switch_to_output(value=True)

    def show(self, image):
        self.display.image(image)

    def close(self):
        self.backlight.value = False
        self.backlight.deinit()
        self.reset.deinit()
        self.dc.deinit()
        self.cs.deinit()
        self.spi.deinit()