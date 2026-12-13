"""Random connected mazes with a pellet-clearing autonomous route."""
class Random:
    def __init__(self,seed):self.seed=seed or 1
    def randrange(self,n):
        self.seed=(1664525*self.seed+1013904223)&0xffffffff
        return self.seed%n
    def choice(self,items):return items[self.randrange(len(items))]

import math
YELLOW=65504
BLUE=1055
class Pacman:
    def __init__(self,seed):
        self.rng=Random(seed)
        self.board=-1
    def maze(self):
        self.cells={(1,1)};self.route=[(1,1)];stack=[(1,1)]
        while stack:
            x,y=stack[-1]
            choices=[(x+dx,y+dy) for dx,dy in ((2,0),(-2,0),(0,2),(0,-2))
                     if 1<=x+dx<12 and 1<=y+dy<18 and (x+dx,y+dy) not in self.cells]
            if choices:
                nx,ny=self.rng.choice(choices);mid=((x+nx)//2,(y+ny)//2)
                self.cells.update((mid,(nx,ny)));self.route.extend((mid,(nx,ny)));stack.append((nx,ny))
            else:
                old=stack.pop()
                if stack:
                    nx,ny=stack[-1];self.route.extend((((old[0]+nx)//2,(old[1]+ny)//2),(nx,ny)))
        self.pellets=set(self.cells);self.eaten=0
    def update(self,t,g):
        # A complete DFS walk clears every reachable pellet before the next maze.
        board=t//24000
        if board!=self.board:self.board=board;self.maze()
        phase=t%24000;position=phase*(len(self.route)-1)/23000
        i=min(len(self.route)-1,int(position))
        for cell in self.route[self.eaten:i+1]:self.pellets.discard(cell)
        self.eaten=i+1
        g.text('1UP HIGH SCORE',8,5)
        g.text(str((len(self.cells)-len(self.pellets))*10+board*1000).zfill(6),8,17)
        for y in range(19):
            for x in range(13):
                px,py=9+x*9,36+y*9
                if (x,y) not in self.cells:
                    g.rect(px,py,8,8,BLUE);g.rect(px+2,py+2,4,4,0)
                elif (x,y) in self.pellets:g.rect(px+4,py+4,1,1,65535)
        a=self.route[i];b=self.route[min(i+1,len(self.route)-1)]
        f=position-int(position) if i<len(self.route)-1 else 0
        x=13+(a[0]+(b[0]-a[0])*f)*9;y=40+(a[1]+(b[1]-a[1])*f)*9
        g.dot(int(x),int(y),4,YELLOW)
        if t//100%2:
            dx,dy=b[0]-a[0],b[1]-a[1]
            for k in range(5):
                for w in range(-k//2,k//2+1):g.rect(x+dx*k-dy*w,y+dy*k+dx*w,1,1,0)
        for j,color in enumerate((63488,64991,2047,64800)):
            cell=self.route[max(0,i-12-j*13)]
            gx,gy=9+cell[0]*9,36+cell[1]*9
            g.dot(gx+4,gy+3,4,color);g.rect(gx,gy+3,9,5,color)
            g.rect(gx+1,gy+2,2,3,65535);g.rect(gx+6,gy+2,2,3,65535)
            g.rect(gx+2,gy+3,1,2,BLUE);g.rect(gx+7,gy+3,1,2,BLUE)
        g.text('PAC-MAN',39,216,YELLOW)
        g.text('DEMO  '+str(max(0,120-t//1000)),24,230)

def create(seed):return Pacman(seed)
