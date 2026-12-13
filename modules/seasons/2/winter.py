from math import sin, pi
from lib.st7789 import rgb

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

