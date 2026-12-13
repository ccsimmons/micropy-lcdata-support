from services.storage import data_path
"""Four bounded, procedural sixty-second seasonal scenes."""
import json
import gc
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

    def __init__(self,path=None,context=None):
        path = data_path('seasons.json') if path is None else path
        self._context=context
        self._scene_name=None
        self._renderer=None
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

    def _scene(self,name):
        if self._scene_name!=name:
            self._renderer=None
            gc.collect()
            self._renderer=self._context.python(name+'.py')
            self._scene_name=name
        self._renderer['oval']=oval
        self._renderer['polygon']=polygon
        return self._renderer

    def close(self):
        self._renderer=None
        self._scene_name=None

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
        self._scene('spring')['spring'](self,display,progress)

    def summer(self,display,progress):
        self._scene('summer')['summer'](self,display,progress)

    def summer_bird(self,display,progress):
        self._scene('summer')['summer_bird'](self,display,progress)

    def fall(self,display,progress,wind=0):
        self._scene('fall')['fall'](self,display,progress,wind)

    def winter(self,display,progress):
        self._scene('winter')['winter'](self,display,progress)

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
    scene=Seasons(context=context)
    if not hasattr(scene,'close'):
        Seasons.close=_close
    if not hasattr(scene,'configure'):
        Seasons.configure=_configure
    return scene
