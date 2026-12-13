"""Autonomous jungle screens: running, jumping and swinging over hazards."""
class Random:
    def __init__(self,seed):self.seed=seed or 1
    def randrange(self,n):
        self.seed=(1664525*self.seed+1013904223)&0xffffffff
        return self.seed%n
    def choice(self,items):return items[self.randrange(len(items))]

import math
HARRY=('..hh....','..hh....','..ss....','.ssss...','..ss....','..pp....','.p..p...','p....p..')
class Pitfall:
    def __init__(self,seed):
        self.seed=seed;self.board=-1
    def update(self,t,g):
        board=t//6000
        if board!=self.board:
            self.board=board;r=Random(self.seed+board)
            self.hazard=r.randrange(3);self.trees=[r.randrange(135) for _ in range(8)]
        p=t%6000/6000
        g.rect(0,24,135,112,11842);g.rect(0,136,135,39,46532)
        g.rect(0,175,135,44,12678);g.rect(0,219,135,21,46467)
        for x in self.trees:
            g.rect(x,25,7,109,23170);g.rect(x-9,29,28,13,5152)
            g.line(x+3,43,x-9,66,23170)
        g.rect(0,23,135,16,5152)
        # Underground passage and ladder echo the two-tier original screen.
        g.rect(0,185,135,26,0)
        for y in range(174,215,7):g.rect(109,y,14,2,65504)
        g.rect(109,174,2,41,65504);g.rect(121,174,2,41,65504)
        if self.hazard==0:
            g.rect(42,136,52,23,0)
            g.rect(42,154,52,4,31695)
            for x in (47,65,83):
                g.rect(x,135,12,5,19968)
                for xx in (x+2,x+8):g.rect(xx,133,2,2,65535)
        elif self.hazard==1:
            g.rect(40,136,55,20,0)
            g.rect(44,137,47,13,64704)
        else:
            for x in (50,68,86):
                g.dot(x-int(p*25)%18,132,5,35328)
                g.rect(x-int(p*25)%18-2,129,3,6,56612)
        x=-12+p*160;y=120
        if .28<p<.76:
            jump=math.sin((p-.28)/.48*math.pi)
            y-=jump*43
        if self.hazard==1:
            angle=math.sin(p*math.pi*2)*.7
            vx=67+math.sin(angle)*56;vy=44+math.cos(angle)*56
            g.line(67,38,vx,vy,46532)
            if .30<p<.70:x,y=vx-5,vy-2
        rows=HARRY
        g.sprite(rows,int(x),int(y),{'h':46532,'s':54698,'p':11842},2)
        leg=int(t//110)%2
        g.line(x+4,y+14,x+(-3 if leg else 10),y+20,54698)
        g.text('PITFALL!',35,5,65504)
        g.text(str(board*100+2000),8,16)
        g.text('HARRY  DEMO',23,226,65504)

def create(seed):return Pitfall(seed)
