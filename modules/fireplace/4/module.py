"""Small procedural fire grid, no additional framebuffer or hardware."""
from random import getrandbits
from lib.st7789 import rgb
from modes.caption import Caption


class Fireplace:
    name = 'fireplace'
    columns, rows = 15, 24

    def __init__(self, context=None):
        self.heat = bytearray(self.columns * self.rows)
        self.age = 0
        self.scene = 'Fire'
        self.match_ms = 0
        self.smoke_ms = 0
        self.settings_path = context.settings_path if context else None
        if self.settings_path:
            from services.content_store import exists, read_json
            if exists(self.settings_path):
                self.scene = read_json(self.settings_path, 256).get('scene', 'Fire')
                if self.scene not in ('Fire', 'Fireplace', 'Match'):
                    self.scene = 'Fire'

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
        if self.scene == 'Match':
            delta = max(0, elapsed_ms)
            self.smoke_ms = min(6000, self.smoke_ms + max(0, self.match_ms + delta - 15000))
            self.match_ms = min(15000, self.match_ms + delta)
            self.draw_match(display)
            self.caption.draw(elapsed_ms, display, self.caption_color)
            return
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
                    if self.scene == 'Fireplace':
                        display.fill_rect(22 + x * 6, 83 + y * 5, (end - x) * 6, 5, self.palette[value])
                    else:
                        display.fill_rect(x * 9, 36 + y * 7, (end - x) * 9, 7, self.palette[value])
                x = end
        display.fill_rect(15, 204, 105, 8, self.log_color)
        if self.scene == 'Fireplace':
            self.draw_hearth(display)
        self.caption.draw(elapsed_ms, display, self.caption_color)

    def draw_hearth(self, display):
        brick, mortar = rgb(117, 63, 46), rgb(49, 43, 40)
        display.fill_rect(7, 55, 121, 27, brick)
        display.fill_rect(7, 82, 15, 122, brick)
        display.fill_rect(112, 82, 16, 122, brick)
        for y in range(55, 204, 12):
            if y < 82:
                display.fill_rect(7, y, 121, 2, mortar)
                for x in range(12 + (12 if (y//12)%2 else 0), 125, 25):
                    display.fill_rect(x, y, 2, 12, mortar)
            else:
                display.fill_rect(7, y, 15, 2, mortar)
                display.fill_rect(112, y, 16, 2, mortar)
        display.fill_rect(2, 49, 131, 8, rgb(167, 115, 76))
        display.fill_rect(3, 204, 129, 9, rgb(103, 95, 87))
        display.fill_rect(28, 193, 78, 7, self.log_color)

    def draw_match(self, display):
        display.fill(0)
        # The flame shrinks to an ember, then leaves a spent match until struck again.
        elapsed = self.match_ms
        self.draw_smoke(display)
        display.fill_rect(63, 126, 9, 78, rgb(189, 143, 88))
        display.fill_rect(63, 126, 9, min(78, elapsed * 78 // 15000), rgb(43, 35, 31))
        display.fill_rect(60, 119, 15, 16, rgb(55, 33, 27) if elapsed >= 15000 else rgb(210, 62, 26))
        if elapsed < 15000:
            height = max(3, (15000-elapsed)*48//15000)
            flicker = getrandbits(2)-1
            for row in range(height):
                width = max(1, row*22//height)
                display.fill_rect(67-width//2+flicker, 122-height+row, width, 1, rgb(255, 99+row*100//height, 12))
            display.fill_rect(65, 117, 5, 6, rgb(255, 240, 135))

    def draw_smoke(self, display):
        # A bounded plume thickens near burnout, then drifts away for six seconds.
        density = max(0, (self.match_ms - 2000) * 12 // 13000)
        remaining = 6000 - self.smoke_ms
        count = density * remaining // 6000
        clock = self.match_ms + self.smoke_ms
        for puff in range(count):
            rise = (clock // 45 + puff * 17) % 100
            height = 3 + rise // 18
            width = 5 + rise // 7
            sway = (clock // 90 + puff * 9) % 32
            sway = sway if sway < 16 else 31 - sway
            x = 67 + sway - 8 - width // 2
            y = 117 - rise * (30 + density * 5) // 100
            shade = (42 + density * 5) * (130 - rise) * remaining // 130 // 6000
            color = rgb(shade, shade, shade)
            display.fill_rect(x + 2, y, width - 4, height, color)
            display.fill_rect(x, y + 2, width, max(1, height - 3), color)

    def configure(self, values):
        if not isinstance(values, dict) or not values or set(values)-{'scene', 'action'}:
            raise ValueError('Choose a fire scene or strike the match')
        scene = values.get('scene', self.scene)
        if scene not in ('Fire', 'Fireplace', 'Match'):
            raise ValueError('Choose Fire, Fireplace or Match')
        if 'action' in values and (values['action'] != 'strike' or scene != 'Match'):
            raise ValueError('Strike is only available for Match')
        if self.settings_path and scene != self.scene:
            from services.content_store import atomic_json
            atomic_json(self.settings_path, {'scene': scene})
        self.scene = scene
        self.match_ms = 0
        self.smoke_ms = 0
        self.heat = bytearray(self.columns*self.rows)
        return {'scene': self.scene}

    def snapshot(self):
        return {'scene': self.scene, 'match_ms': self.match_ms, 'burned_out': self.match_ms >= 15000}

    def close(self):
        pass


def create(context, settings):
    return Fireplace(context)
