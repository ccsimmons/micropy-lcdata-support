from services.storage import data_path
"""Four bounded, procedural sixty-second seasonal scenes."""
import json
import os
from math import sqrt, sin, cos, pi
from lib.st7789 import rgb
from modes.caption import Caption

SEASONS = ('SPRING', 'SUMMER', 'FALL', 'WINTER')


def season_value(value):
    if not isinstance(value,str) or value not in SEASONS:
        raise ValueError('Choose SPRING, SUMMER, FALL or WINTER')
    return value


def oval(display,x,y,width,height,color):
    if width < 1 or height < 1:
        return
    for row in range(height):
        half=int(width*.5*sqrt(max(0,1-((row+.5-height*.5)/(height*.5))**2)))
        left=max(0,x+width//2-half)
        right=min(display.width,x+width//2+max(1,half))
        if 0<=y+row<display.height and right>left:
            display.hline(left,y+row,right-left,color)


def polygon(display,points,color):
    for y in range(min(p[1] for p in points),max(p[1] for p in points)+1):
        edges=[]
        for i,(x1,y1) in enumerate(points):
            x2,y2=points[i-1]
            if (y1<=y<y2) or (y2<=y<y1):
                edges.append(int(x1+(y-y1)*(x2-x1)/(y2-y1)))
        edges.sort()
        for i in range(0,len(edges)-1,2):
            display.hline(edges[i],y,max(1,edges[i+1]-edges[i]+1),color)


class Seasons:
    name='seasons'
    duration_ms=60000
    hold_ms=10000
    wind_ms=5000

    def __init__(self,path=None):
        path = data_path('seasons.json') if path is None else path
        self.path=path
        self.season='SPRING'
        self.elapsed=0
        self.caption=Caption('')
        try:
            if os.stat(path)[6]>128:
                raise ValueError('Season settings too large')
            with open(path) as stream:
                self.season=season_value(json.load(stream)['season'])
        except (OSError,ValueError,KeyError,TypeError):
            pass
        # Small deterministic leaf coordinates: no random full-screen allocation.
        self.leaves=[]
        for i in range(40):
            angle=i*2.399963
            radius=sqrt((i+.5)/40)
            self.leaves.append((67+int(cos(angle)*48*radius),88+int(sin(angle)*49*radius)))

    def configure(self,values):
        if not isinstance(values,dict) or set(values)!={'season'}:
            raise ValueError('Choose a season')
        selected=season_value(values['season'])
        temporary=self.path+'.tmp'
        try:
            with open(temporary,'w') as stream:
                json.dump(dict(season=selected),stream)
            os.rename(temporary,self.path)
        finally:
            try:
                os.remove(temporary)
            except OSError:
                pass
        self.season=selected
        self.elapsed=0

    def cycle_ms(self):
        return self.duration_ms+self.hold_ms+(self.wind_ms if self.season=='FALL' else 0)

    def snapshot(self):
        return dict(season=self.season,choices=list(SEASONS),
                    animation_seconds=60,hold_seconds=10,
                    wind_seconds=5 if self.season=='FALL' else 0,
                    period_seconds=self.cycle_ms()//1000)

    def enter(self):
        pass

    def exit(self):
        pass

    def spring(self,display,progress):
        display.fill(rgb(16,40,37))
        display.fill_rect(0,210,135,30,rgb(71,43,26))
        green=rgb(51,176,64)
        height=int(130*min(1,progress/.75))
        if height:
            display.fill_rect(65,210-height,4,height,green)
        if height>35:
            reach=int(27*min(1,(height-35)/55))
            polygon(display,[(65,185),(65-reach,168-reach//2),(65-reach+3,188),(65,196)],green)
        if height>70:
            reach=int(29*min(1,(height-70)/45))
            polygon(display,[(69,163),(69+reach,145),(69+reach-3,174),(69,183)],rgb(65,195,80))
        bloom=max(0,min(1,(progress-.70)/.30))
        if bloom:
            y=210-height
            w=8+int(37*bloom)
            h=8+int(35*bloom)
            left=67-w//2
            # Three pointed petals and a rounded cup make the tulip silhouette.
            polygon(display,[(left,y-h),(left+w//3,y-h+10),(67,y-h-7),
                             (left+2*w//3,y-h+10),(left+w,y-h),(left+w-3,y-8),
                             (67,y+2),(left+3,y-8)],rgb(231,52,107))
            oval(display,63,y-h//2,9,h//2,rgb(255,100,146))

    def summer(self,display,progress):
        display.fill(rgb(int(8+45*progress),int(17+117*progress),int(43+137*progress)))
        y=205-int(135*progress)
        sun=rgb(255,208,65)
        oval(display,39,y-28,56,56,sun)
        ocean=rgb(int(5+13*progress),int(18+73*progress),int(40+92*progress))
        display.fill_rect(0,170,135,70,ocean)
        display.hline(0,170,135,rgb(61,121,157))
        # Shimmering reflection spreads toward the foreground.
        for row,y_water in enumerate(range(174,239,5)):
            half=int((4+row*2)*progress)
            drift=int(sin(self.elapsed/650+row)*3)
            if half:
                display.hline(67-half+drift,y_water,half*2,rgb(205,167,82))
        ripple=rgb(int(25+30*progress),int(49+72*progress),int(79+88*progress))
        for row,y_water in enumerate(range(178,239,8)):
            for column in range(3):
                x=(column*45+row*13+int(sin(self.elapsed/900+row)*9))%display.width
                display.hline(x,y_water,min(12+row%3*3,display.width-x),ripple)
        if self.duration_ms<=self.elapsed<self.duration_ms+self.hold_ms:
            self.summer_bird(display,(self.elapsed-self.duration_ms)/self.hold_ms)

    def summer_bird(self,display,progress):
        x=-10+int((display.width+20)*progress)
        y=70+int(sin(progress*pi*2)*3)
        wing=int(sin(self.elapsed/130)*3)
        points=((x-5,y+wing),(x-2,y-2),(x,y),(x+2,y-2),(x+5,y+wing))
        for (x1,y1),(x2,y2) in zip(points,points[1:]):
            if max(x1,x2)>=0 and min(x1,x2)<display.width:
                display.line(max(0,min(display.width-1,x1)),y1,
                             max(0,min(display.width-1,x2)),y2,rgb(10,16,24))

    def fall(self,display,progress,wind=0):
        display.fill(rgb(24,26,36))
        display.fill_rect(0,211,135,29,rgb(71,46,28))
        bark=rgb(131,80,44)
        display.fill_rect(63,101,8,111,bark)
        for x,y in ((28,68),(105,64),(42,110),(94,104),(69,45)):
            display.line(67,151,x,y,bark)
            display.line(68,151,x+1,y,bark)
        if wind>=1:
            return  # Hold clean bare branches after the gust clears every leaf.
        colors=((234,126,36),(220,64,35),(245,184,45))
        for i,(x,y) in enumerate(self.leaves):
            change=max(0,min(1,(progress-i/40*.08)/.30))
            target=colors[i%3]
            green=(51,160,66)
            color=rgb(*(int(a+(b-a)*change) for a,b in zip(green,target)))
            # Leaves finish changing color before the first one drops.
            start=.40+i/40*.43
            fall=max(0,min(1,(progress-start)/.17))
            if fall>0:
                y=int(y+(204+i%7-y)*fall)
                x+=int(sin(fall*9+i)*8*(1-fall))
            if wind>0:
                gust=max(0,min(1,(wind-i%5*.02)/.50))
                if gust>=1:
                    continue
                x+=int(gust*(display.width+100))
                y-=int(sin(gust*pi)*45+sin(gust*24+i)*7)
            oval(display,x-3,y-3,7,6,color)

    def winter(self,display,progress):
        display.fill(rgb(10,20,39))
        # Draw the parked car first; accumulating snow naturally buries it.
        display.fill_rect(0,211,135,29,rgb(46,55,67))
        red=rgb(213,39,43)
        polygon(display,[(47,190),(57,177),(80,177),(92,190)],red)
        polygon(display,[(54,188),(60,180),(67,180),(67,188)],rgb(156,208,232))
        polygon(display,[(70,180),(78,180),(86,188),(70,188)],rgb(156,208,232))
        display.fill_rect(38,190,62,14,red)
        display.fill_rect(38,196,5,4,rgb(255,224,136))
        display.fill_rect(96,196,4,4,rgb(255,114,86))
        for x in (48,83):
            oval(display,x,199,12,12,rgb(12,15,20))
            oval(display,x+3,202,6,6,rgb(149,160,172))
        snow=rgb(240,246,255)
        level=int(display.height*progress)
        # Snow accumulates to the very top by sixty seconds.
        if level:
            display.fill_rect(0,display.height-level,display.width,level,snow)
        for i in range(28):
            x=(i*47+int(sin(self.elapsed/1400+i)*5))%display.width
            y=(self.elapsed//(12+i%5)+i*37)%display.height
            if y<display.height-level:
                display.hline(max(0,x-1),y,min(3,display.width-max(0,x-1)),snow)
                if 0<y<display.height-1:
                    display.line(x,y-1,x,y+1,snow)

    def update(self,elapsed_ms,display):
        delta=max(0,elapsed_ms)
        self.elapsed=(self.elapsed+delta)%self.cycle_ms()
        progress=min(1,self.elapsed/self.duration_ms)
        if self.season=='SPRING':
            self.spring(display,progress)
        elif self.season=='SUMMER':
            self.summer(display,progress)
        elif self.season=='FALL':
            wind=max(0,min(1,(self.elapsed-self.duration_ms)/self.wind_ms))
            self.fall(display,progress,wind)
        else:
            self.winter(display,progress)
        color=rgb(20,36,54) if self.season=='WINTER' and progress>=.95 else rgb(255,255,255)
        display.text(self.season,(display.width-len(self.season)*8)//2,12,color)
        caption_color=rgb(20,36,54) if self.season=='WINTER' and int(display.height*progress)>=16 else rgb(255,255,255)
        self.caption.draw(elapsed_ms,display,caption_color)


# API-1 lifecycle entry; rendering and behavior above live in this package.
def _close(self):
    pass


def _configure(self, values):
    if values != {}:
        raise ValueError('This module has no additional settings')


def create(context, settings):
    scene=Seasons()
    if not hasattr(scene,'close'):
        Seasons.close=_close
    if not hasattr(scene,'configure'):
        Seasons.configure=_configure
    return scene
