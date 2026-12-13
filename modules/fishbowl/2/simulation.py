from math import sqrt, sin
from random import getrandbits
from lib.st7789 import rgb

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

