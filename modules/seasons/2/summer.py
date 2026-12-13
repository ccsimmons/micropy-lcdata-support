from math import sin, pi
from lib.st7789 import rgb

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

