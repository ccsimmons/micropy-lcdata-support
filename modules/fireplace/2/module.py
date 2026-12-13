"""Small procedural fire grid, no additional framebuffer or hardware."""
from random import getrandbits
from lib.st7789 import rgb
from modes.caption import Caption


class Fireplace:
    name = 'fireplace'
    columns, rows = 15, 24

    def __init__(self):
        self.heat = bytearray(self.columns * self.rows)
        self.age = 0
        self.log_color = rgb(86, 39, 18)
        self.caption_color = rgb(255, 255, 255)
        self.caption = Caption('COZY')
        self.palette = [rgb(min(255, i * 9), max(0, min(235, (i - 12) * 12)),
                            max(0, (i - 26) * 25)) for i in range(32)]

    def enter(self):
        pass

    def exit(self):
        pass

    def update(self, elapsed_ms, display):
        self.age += max(0, elapsed_ms)
        if self.age >= 70:
            self.age %= 70
            w = self.columns
            for y in range(self.rows - 1):
                for x in range(w):
                    below = (y + 1) * w
                    value = (self.heat[below + x] * 2 + self.heat[below + (x - 1) % w] +
                             self.heat[below + (x + 1) % w]) // 4
                    self.heat[y * w + x] = max(0, value - (getrandbits(2) & 1))
            for x in range(w):
                self.heat[(self.rows - 1) * w + x] = 18 + getrandbits(4) % 14
        display.fill(0)
        # Merge adjacent equal-temperature cells into one C framebuffer operation.
        for y in range(self.rows):
            x = 0
            while x < self.columns:
                value = self.heat[y * self.columns + x]
                end = x + 1
                while end < self.columns and self.heat[y * self.columns + end] == value:
                    end += 1
                if value:
                    display.fill_rect(x * 9, 36 + y * 7, (end - x) * 9, 7, self.palette[value])
                x = end
        display.fill_rect(15, 204, 105, 8, self.log_color)
        self.caption.draw(elapsed_ms, display, self.caption_color)


# API-1 lifecycle entry; rendering and behavior above live in this package.
def _close(self):
    pass


def _configure(self, values):
    if values != {}:
        raise ValueError('This module has no additional settings')


def create(context, settings):
    scene=Fireplace()
    if not hasattr(scene,'close'):
        Fireplace.close=_close
    if not hasattr(scene,'configure'):
        Fireplace.configure=_configure
    return scene
