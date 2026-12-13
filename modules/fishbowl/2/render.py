from math import sqrt, sin
from random import getrandbits
from lib.st7789 import rgb

def draw_fish(self,display,fish):
        x,y=int(fish['x']),int(fish['y'])
        direction=fish['direction']
        species=fish['species']
        colors={'guppy':(244,176,65),'neon_tetra':(41,153,220),
                'betta':(190,48,95),'platy':(246,109,37),'corydoras':(164,156,123)}
        body=rgb(*colors[species]) if fish['alive'] else rgb(125,139,147)
        tail=rgb(125,66,187) if species=='betta' else rgb(236,103,48)
        if species=='corydoras':tail=rgb(108,103,87)
        if species=='neon_tetra':tail=rgb(50,129,167)
        def rect(dx,dy,w,h,color):
            xx=x+dx if direction>0 else x-dx-w+1
            xx=max(0,xx);yy=max(0,y+dy)
            w=min(w,display.width-xx);h=min(h,display.height-24-yy)
            if w>0 and h>0:display.fill_rect(xx,yy,w,h,color)
        fin=1 if (self.elapsed//140)%2 else 0
        span=8 if species=='betta' else 5 if species in ('guppy','platy') else 3
        for row in range(-span,span+1):
            width=max(2,span-abs(row)//2+fin)
            rect(-8-width,row,width,1,tail)
        height=5 if species in ('betta','platy') else 3
        for row in range(-height,height+1):
            half=max(2,7-int(abs(row)*.8))
            rect(-half,row,half*2+1,1,body)
        if species=='neon_tetra':
            rect(-6,-1,12,1,rgb(75,244,255));rect(-4,2,8,2,rgb(246,49,64))
        elif species=='betta':
            rect(-6,5,10,2+fin,tail);rect(-4,-7,7,2+fin,tail)
        elif species=='guppy':
            rect(-2,-5,4,2,rgb(248,208,104))
        elif species=='platy':
            rect(-5,-1,2,2,rgb(31,40,50))
        else:
            rect(-4,-1,2,1,rgb(63,65,56));rect(6,3,5,1,rgb(204,195,163))
            rect(6,4,3,1,rgb(204,195,163))
        rect(4,-2,2,2,rgb(245,249,255));rect(5,-1,1,1,rgb(8,13,20))
        if not fish['alive']:
            rect(4,-2,3,1,rgb(8,13,20));rect(5,-3,1,3,rgb(8,13,20))

def draw_scoops(self,display):
        green=rgb(50,225,91)
        mesh=rgb(28,135,62)
        for scoop in self.scoops:
            fish=scoop['fish'].copy()
            age=scoop['age']
            # Net descends, catches the fish, then lifts it out of the bowl.
            original_y=fish['y']
            y=8+(original_y-8)*min(1,age/800) if age<800 else original_y-(original_y+20)*(age-800)/1600
            if y<-12:
                continue
            x=max(18,min(116,int(fish['x'])))
            y=max(12,int(y))
            fish['dead_ms']=0
            if age>=800:
                fish['x'],fish['y']=x,y
            self.draw_fish(display,fish)
            for dx in range(-12,13,6):
                display.line(x+dx,y-9,x+dx,y+9,mesh)
            for dy in range(-6,7,6):
                display.line(x-15,y+dy,x+15,y+dy,mesh)
            display.line(x-16,y-10,x+16,y-10,green)
            display.line(x-16,y+10,x+16,y+10,green)
            display.line(x-16,y-10,x-16,y+10,green)
            display.line(x+16,y-10,x+16,y+10,green)
            display.line(x+16,y,x+16,0,green)

def update(self,elapsed_ms,display):
        self.advance(elapsed_ms)
        display.fill(rgb(4,10,20))
        edge=rgb(120,172,195)
        for dy in range(-85,86):
            half=int(62*sqrt(max(0,1-(dy/86)**2)))
            display.hline(67-half,119+dy,2*half+1,edge)
            if half>2:display.hline(69-half,119+dy,2*half-3,rgb(7,43,66))
        display.fill_rect(39,29,57,4,edge)
        display.hline(42,33,51,rgb(178,221,231))
        display.fill_rect(40,197,55,4,rgb(151,124,85))
        for i in range(16):
            display.fill_rect(42+i*3,197+i%3,2,2,rgb(190,166,108))
        for x in (45,88):
            for branch in range(3):
                tip=x+int(sin(self.elapsed/1300+branch)*4)
                display.line(x,196,tip+branch*3-3,175-branch*7,rgb(36,126,93))
        for i in range(3):
            y=184-(self.elapsed//75+i*39)%131
            low,high=self.limits(y)
            x=max(low,min(high,43+i*24))
            display.hline(x,y,3,rgb(98,172,197));display.hline(x+1,y+2,2,rgb(98,172,197))
        for pellet in self.food:
            display.fill_rect(int(pellet['x']),int(pellet['y']),3,3,rgb(238,191,91))
        for fish in self.fish:self.draw_fish(display,fish)
        self.draw_scoops(display)
        previous=self.caption.offset
        self.caption.draw(elapsed_ms,display,rgb(235,248,255))
        if self.caption.scroll and self.caption.offset<previous:
            self.next_caption()

