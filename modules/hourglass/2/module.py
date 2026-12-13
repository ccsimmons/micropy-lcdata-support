from services.storage import data_path
"""One-minute repeating sand timer, procedural drawing and saved sand color."""
import json
import os
from lib.st7789 import rgb
from modes.caption import Caption


def color_hex(value):
    if not isinstance(value,str) or len(value)!=7 or value[0]!='#' or any(c not in '0123456789abcdefABCDEF' for c in value[1:]):
        raise ValueError('Expected sand color #RRGGBB')
    return value.upper()


class Hourglass:
    name = 'hourglass'
    duration_ms = 60000

    def __init__(self, path=None):
        path = data_path('hourglass.json') if path is None else path
        self.path = path
        self.elapsed = 0
        self.caption = Caption('Ticking away the moments that make up a dull day', True, 12)
        self.color = '#E5BC69'
        try:
            if os.stat(path)[6] > 128:
                raise ValueError('Hourglass settings too large')
            with open(path) as stream:
                self.color = color_hex(json.load(stream)['color'])
        except (OSError,ValueError,KeyError,TypeError):
            pass
        self.apply_color()
        self.widths = [2 * (3 + int(i * .58)) + 1 for i in range(67)]
        self.capacity = sum(self.widths)

    def apply_color(self):
        channels=tuple(int(self.color[i:i+2],16) for i in (1,3,5))
        self.sand = rgb(*channels)
        self.sand_light = rgb(*(min(255,c+65) for c in channels))
        self.sand_shadow = rgb(*(c*3//5 for c in channels))

    def configure(self, values):
        if not isinstance(values,dict) or set(values)!={'color'}:
            raise ValueError('Expected sand color')
        selected = color_hex(values['color'])
        temporary = self.path + '.tmp'
        try:
            with open(temporary,'w') as stream:
                json.dump(dict(color=selected),stream)
            os.rename(temporary,self.path)
        finally:
            try:
                os.remove(temporary)
            except OSError:
                pass
        self.color = selected
        self.apply_color()

    def snapshot(self):
        return dict(color=self.color, period_seconds=60)

    def enter(self):
        pass

    def exit(self):
        pass

    def draw_stream(self,display,surface_y):
        # Continue through the empty lower chamber to the rising sand surface.
        end=max(123,surface_y)
        display.fill_rect(66,111,3,end-111,self.sand_shadow)
        phase=self.elapsed//35
        for y in range(111,end):
            if (y-phase)%9<4:
                display.fill_rect(66,y,3,1,self.sand)
                display.fill_rect(67,y,1,1,self.sand_light)
        if surface_y>130:
            side=-1 if phase%2 else 1
            display.fill_rect(67+side*4,surface_y-2,2,1,self.sand_light)
            display.fill_rect(67-side*3,surface_y-4,1,1,self.sand_light)

    def update(self, elapsed_ms, display):
        delta = max(0,elapsed_ms)
        # Show the completed empty-top state before starting the next cycle.
        if self.elapsed >= self.duration_ms:
            self.elapsed = (self.elapsed + delta) % self.duration_ms
        else:
            self.elapsed = min(self.duration_ms,self.elapsed + delta)
        display.fill(0)
        white = rgb(224,228,233)
        glass = rgb(122,150,168)
        display.text('HOURGLASS',31,15,white)
        display.fill_rect(17,34,101,6,white)
        display.fill_rect(17,195,101,6,white)
        display.fill_rect(19,37,97,3,rgb(117,126,139))
        display.fill_rect(19,198,97,3,rgb(117,126,139))
        display.fill_rect(18,40,3,155,glass)
        display.fill_rect(114,40,3,155,glass)
        for left,right,y,end_y in ((24,110,42,112),(24,110,192,120)):
            display.line(left,y,64,end_y,glass)
            display.line(right,y,70,end_y,glass)
            display.line(left+1,y,65,end_y,rgb(173,197,211))
        display.line(64,112,64,120,glass)
        display.line(70,112,70,120,glass)
        fallen = self.capacity * self.elapsed // self.duration_ms
        remaining = self.capacity - fallen
        for i,width in enumerate(self.widths):
            count = min(width,remaining)
            if count:
                display.hline(67-count//2,110-i,count,self.sand)
                remaining -= count
        surface_y=189
        for i in range(66,-1,-1):
            count = min(self.widths[i],fallen)
            if count:
                display.hline(67-count//2,122+i,count,self.sand)
                fallen -= count
                surface_y=122+i
        if self.elapsed < self.duration_ms:
            self.draw_stream(display,surface_y)
        self.caption.draw(elapsed_ms,display,white)


# API-1 lifecycle entry; rendering and behavior above live in this package.
def _close(self):
    pass


def _configure(self, values):
    if values != {}:
        raise ValueError('This module has no additional settings')


def create(context, settings):
    scene=Hourglass()
    if not hasattr(scene,'close'):
        Hourglass.close=_close
    if not hasattr(scene,'configure'):
        Hourglass.configure=_configure
    return scene
