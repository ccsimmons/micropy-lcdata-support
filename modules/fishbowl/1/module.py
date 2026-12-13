from services.storage import data_path
"""Small procedural aquarium; up to five fish and fictional Betta predation."""
import json
import os
from math import sqrt, sin
from random import getrandbits
from lib.st7789 import rgb
from modes.caption import Caption

SPECIES=(('betta','Betta Fish'),('corydoras','Corydoras Catfish'),('guppy','Guppy'),
         ('neon_tetra','Neon Tetra'),('platy','Platy'))
IDS=tuple(item[0] for item in SPECIES)


def randint(low,high):
    return low+getrandbits(16)%(high-low+1)


def validate_stock(stock):
    if not isinstance(stock,list) or len(stock)>5 or any(type(item) is not str or item not in IDS for item in stock):
        raise ValueError('Choose up to five supported fish')
    return list(stock)


class Fishbowl:
    name='fishbowl'
    fixed_caption=True

    def __init__(self,path=None):
        path = data_path('fishbowl.json') if path is None else path
        self.path=path
        self.stock=['guppy','neon_tetra','corydoras']
        self.caption=Caption('')
        self.elapsed=0
        try:
            if os.stat(path)[6]>256:
                raise ValueError('Fish settings too large')
            with open(path) as stream:
                values=json.load(stream)
            if not isinstance(values,dict) or set(values)!={'fish'}:
                raise ValueError('Invalid fish settings')
            self.stock=validate_stock(values['fish'])
        except (OSError,ValueError,TypeError,KeyError):
            pass
        self.restock()

    @staticmethod
    def limits(y):
        # Account for sprite width/height inside the curved glass walls.
        far=max(abs(y-10-119),abs(y+10-119))
        half=max(18,int(59*sqrt(max(0,1-(far/84)**2))))-17
        return 67-half,67+half

    def new_fish(self,species):
        y=randint(174,183) if species=='corydoras' else randint(59,158)
        low,high=self.limits(y)
        fish=dict(species=species,x=float(randint(low,high)),y=float(y),
                  tx=67.,ty=float(y),vx=0.,vy=0.,direction=1,
                  turn_ms=0,alive=True,dead_ms=0,eaten=0,meal_ms=0,cause=None)
        self.wander(fish)
        return fish

    def wander(self,fish):
        y=randint(174,183) if fish['species']=='corydoras' else randint(55,167)
        low,high=self.limits(y)
        fish['tx']=float(randint(low,high))
        fish['ty']=float(y)
        fish['turn_ms']=randint(1400,4200)

    def restock(self):
        self.fish=[self.new_fish(species) for species in self.stock]
        self.elapsed=0
        self.attack_ready_ms=10000
        self.scoops=[]
        self.food=[]
        self.name_index=0
        self.next_caption()

    def next_caption(self, announcement=None):
        names=[dict(SPECIES)[f['species']] for f in self.fish if f['alive']]
        if announcement is not None:
            text=announcement
        elif names:
            text=names[self.name_index % len(names)]
            self.name_index=(self.name_index+1) % len(names)
        else:
            text='EMPTY'
        self.caption=Caption(text, scroll=text!='EMPTY', speed=12)
        self.caption.restart()

    def configure(self,values):
        if not isinstance(values,dict) or values.get('action') not in ('add','remove','restock','feed'):
            raise ValueError('Choose a fish action')
        action=values['action']
        if action=='feed':
            if set(values)!={'action'}:
                raise ValueError('Expected feed action')
            if not any(f['alive'] for f in self.fish):
                raise ValueError('No swimming fish to feed')
            # Replace the current handful, bounding memory even on repeated taps.
            self.food=[dict(x=float(randint(49,85)),y=float(randint(35,48)),age=0) for _ in range(10)]
            return
        if action=='restock':
            if set(values)!={'action'}:
                raise ValueError('Expected restock action')
            self.restock()
            return
        stock=list(self.stock)
        if action=='add':
            if set(values)!={'action','species'} or type(values['species']) is not str or values['species'] not in IDS or len(stock)>=5:
                raise ValueError('Choose a supported fish; bowl holds five')
            stock.append(values['species'])
        else:
            if set(values)!={'action','index'} or type(values['index']) is not int or not 0<=values['index']<len(stock):
                raise ValueError('Choose a fish to remove')
            del stock[values['index']]
        temporary=self.path+'.tmp'
        try:
            with open(temporary,'w') as stream:
                json.dump(dict(fish=stock),stream)
            os.rename(temporary,self.path)
        finally:
            try:
                os.remove(temporary)
            except OSError:
                pass
        self.stock=stock
        if action=='add':
            self.fish.append(self.new_fish(values['species']))
        else:
            removed=self.fish.pop(values['index'])
            self.scoops.append(dict(fish=removed.copy(),age=0))
            self.scoops=self.scoops[-5:]
        self.name_index=0
        self.next_caption()

    def snapshot(self):
        names=dict(SPECIES)
        return dict(overfeed_limit=12,choices=[dict(id=k,name=n) for k,n in SPECIES],limit=5,
                    fish=[dict(index=i,species=f['species'],name=names[f['species']],alive=f['alive'],eaten=f['eaten'],cause=f['cause'])
                          for i,f in enumerate(self.fish)])

    def enter(self):
        pass

    def exit(self):
        pass

    def advance(self,elapsed_ms):
        elapsed=max(0,elapsed_ms)
        self.elapsed+=elapsed
        for scoop in self.scoops:
            scoop['age']+=min(100,elapsed)
        self.scoops=[s for s in self.scoops if s['age']<2400]
        dt=min(100,elapsed)/1000
        for pellet in self.food:
            pellet['age']+=min(100,elapsed)
            pellet['y']=min(190,pellet['y']+12*dt)
            low,high=self.limits(pellet['y'])
            pellet['x']=max(low,min(high,pellet['x']))
        self.food=[p for p in self.food if p['age']<14000]
        attacks=[]
        if self.elapsed>=self.attack_ready_ms and not self.food:
            for attacker in self.fish:
                if not attacker['alive'] or attacker['species']!='betta':
                    continue
                targets=[f for f in self.fish if f['alive'] and f is not attacker]
                rivals=[f for f in targets if f['species']=='betta']
                if targets:
                    target=min(rivals or targets,key=lambda f:(f['x']-attacker['x'])**2+(f['y']-attacker['y'])**2)
                    attacks.append((attacker,target))
        for fish in self.fish:
            fish['meal_ms']=max(0,fish['meal_ms']-min(100,elapsed))
            if fish['meal_ms']==0:
                fish['eaten']=0
            if not fish['alive']:
                fish['dead_ms']+=elapsed
                fish['y']=max(53,fish['y']-dt*9)
                low,high=self.limits(fish['y'])
                fish['x']=max(low,min(high,fish['x']))
                continue
            fish['turn_ms']-=elapsed
            speed=9 if fish['species']=='corydoras' else 15
            if self.food:
                pellet=min(self.food,key=lambda p:(p['x']-fish['x'])**2+(p['y']-fish['y'])**2)
                fish['tx'],fish['ty']=pellet['x'],max(53,pellet['y'])
                speed=28 if fish['species']!='corydoras' else 16
            elif any(fish is attacker for attacker,target in attacks):
                target=next(target for attacker,target in attacks if attacker is fish)
                fish['tx'],fish['ty']=target['x'],target['y']
                speed=22
            else:
                if fish['turn_ms']<=0 or abs(fish['tx']-fish['x'])+abs(fish['ty']-fish['y'])<4:
                    self.wander(fish)
            dx,dy=fish['tx']-fish['x'],fish['ty']-fish['y']
            length=max(.01,sqrt(dx*dx+dy*dy))
            blend=min(1,dt*4)
            fish['vx']+=(dx/length*speed-fish['vx'])*blend
            fish['vy']+=(dy/length*speed-fish['vy'])*blend
            fish['y']=max(53,min(184,fish['y']+fish['vy']*dt))
            low,high=self.limits(fish['y'])
            fish['x']=max(low,min(high,fish['x']+fish['vx']*dt))
            if abs(fish['vx'])>1:
                fish['direction']=1 if fish['vx']>0 else -1
        for fish in self.fish:
            if fish['alive']:
                pellet=next((p for p in self.food if (p['x']-fish['x'])**2+(p['y']-fish['y'])**2<81),None)
                if pellet is not None:
                    self.food.remove(pellet)
                    if fish['meal_ms']==0:
                        fish['meal_ms']=30000
                    fish['eaten']+=1
                    if fish['eaten']>=12:
                        fish['alive']=False
                        fish['dead_ms']=0
                        fish['cause']='overfed'
                        self.next_caption(dict(SPECIES)[fish['species']]+' OVERFED')
        for attacker,target in attacks:
            if not target['alive'] or not attacker['alive']:
                continue
            if (target['x']-attacker['x'])**2+(target['y']-attacker['y'])**2>=100:
                continue
            # Either rival can win a Betta duel, independent of roster order.
            if target['species']=='betta' and getrandbits(1):
                attacker,target=target,attacker
            target['alive']=False
            target['cause']='betta'
            target['dead_ms']=0
            self.attack_ready_ms=self.elapsed+15000
            self.next_caption(dict(SPECIES)[target['species']]+' DEFEATED')
            break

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


# API-1 lifecycle entry; rendering and behavior above live in this package.
def _close(self):
    pass


def _configure(self, values):
    if values != {}:
        raise ValueError('This module has no additional settings')


def create(context, settings):
    scene=Fishbowl()
    if not hasattr(scene,'close'):
        Fishbowl.close=_close
    if not hasattr(scene,'configure'):
        Fishbowl.configure=_configure
    return scene
