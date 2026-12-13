"""Cooperative attract-mode player; games are separately verified packages."""
import math
import random

class Canvas:
    def __init__(self, display): self.d = display
    def rect(self,x,y,w,h,c):
        x,y,w,h=int(x),int(y),int(w),int(h)
        xx,yy=max(0,x),max(0,y)
        w,h=min(135,x+w)-xx,min(240,y+h)-yy
        if w>0 and h>0:self.d.fill_rect(xx,yy,w,h,c)
    def line(self,x,y,xx,yy,c):
        # Bounded integer rasterization, clipping each pixel at the display edge.
        x,y,xx,yy=int(x),int(y),int(xx),int(yy)
        steps=max(abs(xx-x),abs(yy-y),1)
        for i in range(steps+1):self.rect(x+(xx-x)*i//steps,y+(yy-y)*i//steps,1,1,c)
    def dot(self,x,y,r,c):
        for dy in range(-r,r+1):
            w=int(math.sqrt(max(0,r*r-dy*dy)))
            self.rect(x-w,y+dy,2*w+1,1,c)
    def text(self,s,x,y,c=65535):self.d.text(s,int(x),int(y),c)
    def sprite(self,rows,x,y,palette,scale=1):
        for yy,row in enumerate(rows):
            for xx,p in enumerate(row):
                if p!='.':self.rect(x+xx*scale,y+yy*scale,scale,scale,palette[p])

class VideoGame:
    fixed_caption=True
    def __init__(self,context,settings):
        self.library=context.library
        self.game=None
        self.scene=None
        self.elapsed=0
        available=self.library.catalog
        selected=settings.get('game','pacman')
        if selected not in [g['id'] for g in available]:
            selected=available[0]['id'] if available else None
        if selected is not None:self.configure({'game':selected})
    def configure(self,values):
        if not isinstance(values,dict) or set(values)!={'game'}:
            raise ValueError('Select a game')
        game=values['game']
        scene=self.library.load(game)['create'](random.getrandbits(24))
        self.game,self.scene,self.elapsed=game,scene,0
        return {'game':game}
    def snapshot(self):
        return dict(game=self.game,games=self.library.catalog,elapsed_ms=self.elapsed,
                    duration_ms=120000,phase=self.phase())
    def phase(self):
        if self.elapsed<120000:return 'demo'
        if self.game=='pole_position' and self.elapsed<130000:return 'wreck'
        return 'game_over'
    def enter(self):pass
    def exit(self):pass
    def close(self):self.scene=None
    def update(self,elapsed_ms,display):
        self.elapsed+=max(0,int(elapsed_ms))
        display.fill(0)
        g=Canvas(display)
        end=130000 if self.game=='pole_position' else 120000
        if self.scene is None:
            g.text('No games',35,98)
            g.text('Download games',11,118)
            return
        if self.elapsed>=end+10000:
            self.configure({'game':self.game})
        if self.phase()=='game_over':
            g.text('Game Over',31,75,63488)
            for text,y in [('Please deposit',111),('a quarter',127),('to continue',143)]:
                g.text(text,(135-len(text)*8)//2,y)
            return
        self.scene.update(min(self.elapsed,120000),g)

def create(context,settings):return VideoGame(context,settings)
