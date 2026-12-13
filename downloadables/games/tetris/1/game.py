"""Tetromino rotation/placement AI, line clears and timed terminal stack."""
class Random:
    def __init__(self,seed):self.seed=seed or 1
    def randrange(self,n):
        self.seed=(1664525*self.seed+1013904223)&0xffffffff
        return self.seed%n
    def choice(self,items):return items[self.randrange(len(items))]

SHAPES=(((0,0),(1,0),(2,0),(3,0)),((0,0),(1,0),(0,1),(1,1)),
        ((0,0),(1,0),(2,0),(1,1)),((1,0),(2,0),(0,1),(1,1)),
        ((0,0),(1,0),(1,1),(2,1)),((0,0),(0,1),(1,1),(2,1)),
        ((2,0),(0,1),(1,1),(2,1)))
COLORS=(2047,65504,63519,2016,63488,31,64512)
class Tetris:
    def __init__(self,seed):
        self.rng=Random(seed);self.grid=[[0]*10 for _ in range(20)]
        self.last=0;self.lines=0;self.count=0;self.ending=None;self.spawn()
    def fits(self,shape,x,y):
        return all(0<=x+dx<10 and y+dy<20 and (y+dy<0 or not self.grid[y+dy][x+dx]) for dx,dy in shape)
    def spawn(self):
        self.kind=self.rng.randrange(7);shape=SHAPES[self.kind]
        options=[]
        for _ in range(4):
            for x in range(11-max(dx for dx,dy in shape)-1):
                y=-2
                if not self.fits(shape,x,y):continue
                while self.fits(shape,x,y+1):y+=1
                if y<0:continue
                test=[row[:] for row in self.grid]
                for dx,dy in shape:test[y+dy][x+dx]=self.kind+1
                full=sum(all(row) for row in test)
                heights=[];holes=0
                for col in range(10):
                    top=next((r for r in range(20) if test[r][col]),20)
                    heights.append(20-top)
                    holes+=sum(not test[r][col] for r in range(top,20))
                cost=sum(heights)+holes*8+sum(abs(heights[i]-heights[i+1]) for i in range(9))*2-full*18
                options.append((cost,shape,x,y))
            rotated=[(-dy,dx) for dx,dy in shape]
            mx=min(dx for dx,dy in rotated);my=min(dy for dx,dy in rotated)
            shape=tuple((dx-mx,dy-my) for dx,dy in rotated)
        if options:
            _,self.shape,self.x,self.target=min(options,key=lambda v:v[0])
        else:
            # Attract mode starts another board on an early top-out.
            self.grid=[[0]*10 for _ in range(20)];self.shape=SHAPES[self.kind];self.x=3;self.target=18-max(y for x,y in self.shape)
    def update(self,t,g):
        if t>=108000 and self.ending is None:
            # Plan legal losing drops on a temporary 200-cell board. Spread them
            # across the closing twelve seconds so the final piece reaches the rim.
            saved=[row[:] for row in self.grid];self.ending=[]
            for _ in range(50):
                kind=self.rng.randrange(7);shape=SHAPES[kind];choices=[]
                for x in range(10-max(dx for dx,dy in shape)):
                    y=-2
                    while self.fits(shape,x,y+1):y+=1
                    if y>=0:choices.append((y,x))
                if not choices:break
                y,x=min(choices)
                self.ending.append((kind,shape,x,y))
                for dx,dy in shape:self.grid[y+dy][x+dx]=kind+1
                if any(self.grid[0]):break
            self.grid=saved;self.end_index=0
        if self.ending is None:
            tick=t//1000
            for _ in range(min(4,max(0,tick-self.last))):
                for dx,dy in self.shape:self.grid[self.target+dy][self.x+dx]=self.kind+1
                rows=[row for row in self.grid if not all(row)]
                cleared=20-len(rows);self.lines+=cleared
                self.grid=[[0]*10 for _ in range(cleared)]+rows
                self.count+=1;self.spawn()
            self.last=tick
            fall=(t%1000)/1000
        else:
            progress=min(len(self.ending),(t-108000)*len(self.ending)/11000)
            index=min(len(self.ending),int(progress))
            while self.end_index<index:
                kind,shape,x,y=self.ending[self.end_index]
                for dx,dy in shape:self.grid[y+dy][x+dx]=kind+1
                self.end_index+=1
            if index<len(self.ending):
                self.kind,self.shape,self.x,self.target=self.ending[index]
            fall=progress-int(progress)
        g.text('TETRIS',43,5)
        g.text('LINES '+str(self.lines).zfill(3),20,19)
        g.rect(15,35,104,184,65535);g.rect(17,37,100,180,0)
        for row in range(20):
            for col in range(10):
                value=self.grid[row][col]
                if value:self.block(g,col,row,COLORS[value-1])
        if t<120000 and (self.ending is None or self.end_index<len(self.ending)):
            y=int(-2+(self.target+2)*fall)
            for dx,dy in self.shape:
                if 0<=y+dy<20:self.block(g,self.x+dx,y+dy,COLORS[self.kind])
        g.text('DEMO',51,229)
    def block(self,g,x,y,c):
        x,y=17+x*10,37+y*9
        g.rect(x,y,9,8,c);g.rect(x+1,y+1,6,1,65535)

def create(seed):return Tetris(seed)
