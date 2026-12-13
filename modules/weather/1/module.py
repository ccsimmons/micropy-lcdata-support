"""Animated current weather; renderer never performs network or file IO."""
from math import sin, cos, pi, sqrt
from lib.st7789 import rgb
from modes.caption import Caption
from config import WEATHER_DEFAULT_CITY, WEATHER_REFRESH_MS


def kind(code):
    if code==0:
        return 'CLEAR'
    if code in (1,2):
        return 'PARTLY CLOUDY'
    if code==3:
        return 'CLOUDY'
    if code in (45,48):
        return 'FOG'
    if code in (71,73,75,77,85,86):
        return 'SNOW'
    if code in (95,96,99):
        return 'THUNDERSTORM'
    if code in (51,53,55,56,57,61,63,65,66,67,80,81,82):
        return 'RAIN'
    return 'WEATHER'


class Weather:
    name='weather'

    def __init__(self):
        self.city=dict(WEATHER_DEFAULT_CITY)
        self.current=None
        self.age_ms=0
        self.stale=True
        self.elapsed=0
        self.caption=Caption('')

    def enter(self):
        pass

    def exit(self):
        pass

    @staticmethod
    def circle(display,x,y,r,color):
        for dy in range(-r,r+1):
            half=int(sqrt(r*r-dy*dy))
            display.hline(x-half,y+dy,half*2+1,color)

    def cloud(self,display,x,y):
        color=rgb(180,195,215)
        self.circle(display,x-19,y,14,color)
        self.circle(display,x,y-8,20,color)
        self.circle(display,x+21,y,14,color)
        display.fill_rect(x-20,y,43,14,color)

    @staticmethod
    def temperature(display,value,color):
        # Large seven-segment numbers, using the existing framebuffer only.
        segments={'0':'abcedf','1':'bc','2':'abged','3':'abgcd','4':'fgbc',
                  '5':'afgcd','6':'afgecd','7':'abc','8':'abcdefg','9':'abfgcd','-':'g'}
        rectangles={'a':(3,0,12,3),'b':(15,3,3,12),'c':(15,18,3,12),
                    'd':(3,30,12,3),'e':(0,18,3,12),'f':(0,3,3,12),'g':(3,15,12,3)}
        label=str(int(round(value)))
        x0=(display.width-(len(label)*23+12))//2
        for index,char in enumerate(label):
            for key in segments.get(char,''):
                x,y,w,h=rectangles[key]
                display.fill_rect(x0+index*23+x,138+y,w,h,color)
        display.text('F',x0+len(label)*23,141,color)

    def update(self,elapsed_ms,display):
        self.elapsed=(self.elapsed+max(0,elapsed_ms))%12000
        white=rgb(245,248,255)
        night=self.current is not None and not self.current['is_day']
        sky=rgb(7,12,30) if night else rgb(12,35,61)
        display.fill(sky)
        name=self.city['name'].split(',')[0].upper()[:16]
        display.text(name,(display.width-len(name)*8)//2,10,white)
        if self.current is None:
            display.text('WAITING FOR',23,94,white)
            display.text('WEATHER'+'.'*(1+self.elapsed//500%3),23,108,white)
            display.text('OPEN-METEO',27,197,white)
            self.caption.draw(elapsed_ms,display,white)
            return
        condition=kind(self.current['weather_code'])
        phase=self.elapsed/1000
        if condition in ('CLEAR','PARTLY CLOUDY'):
            x=67 if condition=='CLEAR' else 47
            if night:
                self.circle(display,x,65,21,rgb(240,236,197))
                self.circle(display,x+10,58,19,sky)
                for i in range(5):
                    if (self.elapsed//600+i)%3:
                        display.fill_rect(15+i*24,39+i%2*18,2,2,white)
            else:
                yellow=rgb(255,207,61)
                self.circle(display,x,66,19,yellow)
                for i in range(8):
                    angle=i*pi/4+phase*.3
                    display.line(x+int(cos(angle)*24),66+int(sin(angle)*24),x+int(cos(angle)*31),66+int(sin(angle)*31),yellow)
        if condition not in ('CLEAR','FOG'):
            self.cloud(display,67+int(sin(phase)*4),78)
        if condition in ('RAIN','THUNDERSTORM','SNOW'):
            for i in range(7):
                x=30+i*12
                y=95+(self.elapsed//(45 if condition=='SNOW' else 18)+i*9)%29
                if condition=='SNOW':
                    x+=int(sin(phase+i)*3)
                    display.hline(x-2,y,5,white)
                    display.line(x,y-2,x,y+2,white)
                else:
                    display.line(x,y,x-2,y+5,rgb(90,185,255))
            if condition=='THUNDERSTORM' and self.elapsed%1800<250:
                yellow=rgb(255,220,70)
                display.line(70,87,61,103,yellow)
                display.line(61,103,73,101,yellow)
                display.line(73,101,64,118,yellow)
        if condition=='FOG':
            for i in range(5):
                drift=int(sin(phase+i)*6)
                display.fill_rect(24+drift,51+i*12,87,3,rgb(170,190,205))
        display.text(condition,(display.width-len(condition)*8)//2,123,white)
        self.temperature(display,self.current['temperature_2m'],white)
        display.text('FEELS {}F'.format(int(round(self.current['apparent_temperature']))),7,186,white)
        display.text('WIND {} MPH'.format(int(round(self.current['wind_speed_10m']))),7,198,white)
        cached=self.stale or self.age_ms>=WEATHER_REFRESH_MS*2
        display.text('CACHED DATA' if cached else 'OPEN-METEO',7,208,rgb(255,170,70) if cached else white)
        self.caption.draw(elapsed_ms,display,white)


# API-1 lifecycle entry; rendering and behavior above live in this package.
def _close(self):
    pass


def _configure(self, values):
    if values != {}:
        raise ValueError('This module has no additional settings')


def create(context, settings):
    scene=Weather()
    if not hasattr(scene,'close'):
        Weather.close=_close
    if not hasattr(scene,'configure'):
        Weather.configure=_configure
    return scene
