from services.storage import data_path
"""Small procedural aquarium; up to five fish and fictional Betta predation."""
import json
import gc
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

    def __init__(self,path=None,context=None):
        path = data_path('fishbowl.json') if path is None else path
        self._simulation=context.python('simulation.py')
        self._simulation['SPECIES']=SPECIES
        gc.collect()
        self._renderer=context.python('render.py')
        gc.collect()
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
        self._simulation['advance'](self,elapsed_ms)

    def draw_fish(self,display,fish):
        self._renderer['draw_fish'](self,display,fish)

    def draw_scoops(self,display):
        self._renderer['draw_scoops'](self,display)

    def update(self,elapsed_ms,display):
        self._renderer['update'](self,elapsed_ms,display)


# API-1 lifecycle entry; rendering and behavior above live in this package.
def _close(self):
    pass


def _configure(self, values):
    if values != {}:
        raise ValueError('This module has no additional settings')


def create(context, settings):
    scene=Fishbowl(context=context)
    if not hasattr(scene,'close'):
        Fishbowl.close=_close
    if not hasattr(scene,'configure'):
        Fishbowl.configure=_configure
    return scene
