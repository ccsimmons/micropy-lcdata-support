"""Approximate mean lunar phase, UTC calendar based and epoch independent."""
from math import cos, pi, sqrt
from time import gmtime
from modes.caption import Caption
from lib.st7789 import rgb

PERIOD = 29.530588853
NAMES = ('NEW MOON', 'WAXING CRESCENT', 'FIRST QUARTER', 'WAXING GIBBOUS',
         'FULL MOON', 'WANING GIBBOUS', 'LAST QUARTER', 'WANING CRESCENT')


def julian_day(utc):
    year, month, day, hour, minute, second = utc[:6]
    if month <= 2:
        year -= 1
        month += 12
    century = year // 100
    return (int(365.25 * (year + 4716)) + int(30.6001 * (month + 1)) + day
            + 2 - century + century // 4 - 1524.5
            + (hour + minute / 60 + second / 3600) / 24)


def phase(utc):
    # Mean cycle anchored at the 2000-01-06 18:14 UTC new moon.
    fraction = ((julian_day(utc) - 2451550.259722) / PERIOD) % 1
    return dict(fraction=fraction, age=fraction * PERIOD,
                illumination=(1 - cos(2 * pi * fraction)) / 2,
                name=NAMES[int(fraction * 8 + .5) % 8])


class MoonPhase:
    name = 'moon_phase'

    def __init__(self):
        self.caption = Caption('')
        self.clock = gmtime

    def enter(self):
        pass

    def exit(self):
        pass

    def update(self, elapsed_ms, display):
        display.fill(rgb(3, 6, 17))
        white = rgb(230, 234, 242)
        display.text('MOON PHASE', 27, 12, white)
        now = self.clock()
        if now[0] < 2026:
            display.text('SET CLOCK', 31, 100, white)
            display.text('CONNECT WI-FI', 15, 120, white)
            return
        info = phase(now)
        fraction = info['fraction']
        # Northern hemisphere convention: waxing bright on right, waning left.
        for dy in range(-47, 48):
            half = int(sqrt(47 * 47 - dy * dy))
            display.hline(67-half, 91+dy, 2*half+1, rgb(28, 34, 48))
            terminator = int(half * cos(2*pi*fraction))
            left, right = ((terminator, half) if fraction < .5 else (-half, -terminator))
            if right > left:
                display.hline(67+left, 91+dy, right-left+1, white)
        label = info['name']
        display.text(label, (135-len(label)*8)//2, 153, white)
        display.text('{}% LIT'.format(round(info['illumination']*100)), 31, 173, white)
        display.text('AGE {:.1f} DAYS'.format(info['age']), 15, 189, white)
        display.text('APPROX / UTC', 19, 205, rgb(140, 151, 177))
        self.caption.draw(elapsed_ms, display, white)


# API-1 lifecycle entry; rendering and behavior above live in this package.
def _close(self):
    pass


def _configure(self, values):
    if values != {}:
        raise ValueError('This module has no additional settings')


def create(context, settings):
    scene=MoonPhase()
    if not hasattr(scene,'close'):
        MoonPhase.close=_close
    if not hasattr(scene,'configure'):
        MoonPhase.configure=_configure
    return scene
