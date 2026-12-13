from math import sin, pi
from lib.st7789 import rgb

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

