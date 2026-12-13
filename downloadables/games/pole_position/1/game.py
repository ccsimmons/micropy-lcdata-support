"""Perspective road, passing rivals and a frozen final wreck."""
import math
class PolePosition:
    def __init__(self,seed):self.seed=seed
    def car(self,g,x,y,s,color):
        g.rect(x-8*s,y-6*s,16*s,10*s,color)
        g.rect(x-5*s,y-12*s,10*s,8*s,color)
        g.rect(x-3*s,y-11*s,6*s,4*s,0)
        for dx in (-10,6):g.rect(x+dx*s,y-5*s,4*s,10*s,0)
        g.rect(x-9*s,y+3*s,18*s,2*s,65535)
    def update(self,t,g):
        wreck=t>=120000
        g.rect(0,25,135,65,24319)
        for x in range(0,135,12):
            h=int(12+9*math.sin(x*.12+t/7000))
            g.rect(x,90-h,12,h,33777)
        g.rect(0,90,135,150,13728)
        curve=math.sin(t/8500+self.seed)*24
        for y in range(90,240):
            z=(y-90)/150;half=4+z*79;center=67+curve*(1-z)*(1-z)
            left,right=int(center-half),int(center+half)
            g.rect(left-4,y,right-left+8,1,65535 if (int(z*20+t/150)%2) else 63488)
            g.rect(left,y,right-left,1,25388)
            if (int(z*28+t/100)%4)<2:
                for lane in (-1,1):g.rect(center+lane*half/3,y,max(1,z*2),1,65535)
        for i,color in enumerate((65504,31,65535)):
            z=((t/4500+i/3)%1)**2
            y=95+z*160;x=67+curve*(1-z)**2+(-1 if i%2 else 1)*(8+z*34)
            if y<216:self.car(g,int(x),int(y),max(1,int(z*2)),color)
        x=67+math.sin(t/1700)*13
        if wreck:
            self.car(g,91,208,2,16904)
            for i in range(12):
                dx=int(math.sin(i*2.4)*23);dy=int(math.cos(i*2.4)*19)
                g.dot(91+dx,198+dy,4+(i%4),65504 if i%2 else 64512)
            g.text('CRASH!',43,154,65504)
        else:self.car(g,int(x),208,2,63488)
        g.rect(0,0,135,25,0);g.text('POLE POSITION',15,4)
        g.text('SPD '+str(0 if wreck else 280+t//300%40),8,16,65504)
        g.text('DEMO',95,16)

def create(seed):return PolePosition(seed)
