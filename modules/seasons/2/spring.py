from math import sin, pi
from lib.st7789 import rgb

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

