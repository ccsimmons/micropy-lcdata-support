"""Independent display mode, preserving the original ten-light twinkle."""
from lib.st7789 import rgb
from modes.lighting import Lighting
from modes.caption import Caption
from config import CAPTION_TEXT, CAPTION_SCROLL, CAPTION_SPEED

POINTS = ((67, 15), (49, 66), (85, 66), (31, 121), (67, 121),
          (103, 121), (13, 178), (49, 178), (85, 178), (121, 178))
COLORS = ((255, 220, 0), (255, 0, 0), (0, 255, 0), (0, 255, 0),
          (255, 0, 0), (0, 255, 0), (255, 0, 0), (0, 255, 0),
          (0, 0, 255), (255, 0, 0))


class ChristmasTree:
    name = "christmas_tree"

    def enter(self):
        if not hasattr(self, "lighting"):
            self.lighting = Lighting()
            self.caption = Caption(CAPTION_TEXT, CAPTION_SCROLL, CAPTION_SPEED)

    def update(self, elapsed_ms, display):
        display.fill(0)
        foliage = rgb(0, 45, 12)
        for y in range(28, 198):
            half = (y - 27) * 63 // 170
            display.hline(67 - half, y, half * 2 + 1, foliage)
        display.fill_rect(59, 198, 16, 18, rgb(100, 45, 10))
        for (x, y), color, level in zip(POINTS, COLORS, self.lighting.step(elapsed_ms)):
            display.fill_rect(x - 3, y - 3, 7, 7,
                              rgb(*(int(c * level) for c in color)))
        self.caption.draw(elapsed_ms, display, rgb(255, 255, 255))

    def exit(self):
        pass


# API-1 lifecycle entry; rendering and behavior above live in this package.
def _close(self):
    pass


def _configure(self, values):
    if values != {}:
        raise ValueError('This module has no additional settings')


def create(context, settings):
    scene=ChristmasTree()
    if not hasattr(scene,'close'):
        ChristmasTree.close=_close
    if not hasattr(scene,'configure'):
        ChristmasTree.configure=_configure
    return scene
