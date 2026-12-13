"""Silent countdown; elapsed time is advanced by the application in every view."""
from modes.caption import Caption
from lib.st7789 import rgb


class Timer:
    name = 'timer'

    def __init__(self):
        self.duration = 300
        self.remaining_ms = self.duration * 1000
        self.running = False
        self.caption = Caption('TIMER')

    def enter(self):
        pass

    def exit(self):
        pass

    def advance(self, elapsed_ms):
        if self.running:
            self.remaining_ms = max(0, self.remaining_ms - max(0, elapsed_ms))
            if not self.remaining_ms:
                self.running = False

    def configure(self, values):
        if not isinstance(values, dict) or set(values) not in ({'action'}, {'action', 'seconds'}):
            raise ValueError('Expected timer action and optional seconds')
        action = values['action']
        if action not in ('start', 'pause', 'reset', 'set'):
            raise ValueError('Unknown timer action')
        if action == 'set':
            seconds = values.get('seconds')
            if type(seconds) is not int or not 1 <= seconds <= 86400:
                raise ValueError('Timer duration must be 1 to 86400 seconds')
            self.duration = seconds
            self.remaining_ms = seconds * 1000
            self.running = False
        elif 'seconds' in values:
            raise ValueError('Seconds only supported with set')
        elif action == 'start':
            if not self.remaining_ms:
                self.remaining_ms = self.duration * 1000
            self.running = True
        elif action == 'pause':
            self.running = False
        else:
            self.running = False
            self.remaining_ms = self.duration * 1000

    def snapshot(self):
        return dict(duration=self.duration, remaining_ms=self.remaining_ms, running=self.running)

    def update(self, elapsed_ms, display):
        display.fill(0)
        white = rgb(255, 255, 255)
        orange = rgb(255, 150, 0)
        seconds = (self.remaining_ms + 999) // 1000
        label = '{:02d}:{:02d}:{:02d}'.format(seconds // 3600, seconds // 60 % 60, seconds % 60)
        display.text('COUNTDOWN', 31, 48, white)
        # Enlarge the built-in font using only a tiny glyph buffer.
        import framebuf
        if not hasattr(self, 'glyph'):
            self.glyph = framebuf.FrameBuffer(bytearray(8), 8, 8, framebuf.MONO_HLSB)
        glyph = self.glyph
        scale = 2
        x0 = (display.width - len(label) * 8 * scale) // 2
        for index, char in enumerate(label):
            glyph.fill(0)
            glyph.text(char, 0, 0, 1)
            for y in range(8):
                for x in range(8):
                    if glyph.pixel(x, y):
                        display.fill_rect(x0 + (index * 8 + x) * scale, 90 + y * scale, scale, scale, orange)
        status = 'TIME IS UP!' if not self.remaining_ms else 'RUNNING' if self.running else 'PAUSED'
        display.text(status, (display.width - len(status) * 8) // 2, 140, white)
        self.caption.draw(elapsed_ms, display, white)


# API-1 lifecycle entry; rendering and behavior above live in this package.
def _close(self):
    pass


def _configure(self, values):
    if values != {}:
        raise ValueError('This module has no additional settings')


def create(context, settings):
    scene=Timer()
    if not hasattr(scene,'close'):
        Timer.close=_close
    if not hasattr(scene,'configure'):
        Timer.configure=_configure
    return scene
