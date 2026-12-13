"""Data-driven pixel characters; only selected artwork stays in RAM."""
from lib.st7789 import rgb
from modes.caption import Caption
from services.character_store import CharacterStore


class Character:
    name='character'

    def __init__(self, store=None):
        self.store=store if store is not None else CharacterStore()

    def enter(self):
        if not hasattr(self,'caption'):
            self.select_character(getattr(self,'initial_character','santa'))
            defaults=self.data['caption']
            self.caption=Caption(defaults['text'],defaults['scroll'],min(12,defaults['speed']))
        self.elapsed=0
        self.pulse_elapsed=0

    def select_character(self, character):
        # Validate/load before replacing current artwork. Keep user's caption.
        data=self.store.load(character)
        colors={key:rgb(*value) for key,value in data['palette'].items()}
        cycle=data['palette_cycle']
        pulse_colors=[rgb(*c) for c in cycle['colors']] if cycle else []
        self.character,self.data,self.colors=character,data,colors
        self.pulse_colors=pulse_colors
        self.duration=sum(step[1] for step in data['sequence'])
        self.elapsed=self.pulse_elapsed=0

    def update(self, elapsed_ms, display):
        elapsed_ms=max(0,elapsed_ms)
        self.elapsed=(self.elapsed+elapsed_ms)%self.duration
        cycle=self.data['palette_cycle']
        if cycle:
            self.pulse_elapsed=(self.pulse_elapsed+elapsed_ms)%sum(cycle['durations'])
            remaining=self.pulse_elapsed
            for index,duration in enumerate(cycle['durations']):
                if remaining<duration:
                    self.colors[cycle['key']]=self.pulse_colors[index]
                    break
                remaining-=duration
        remaining=self.elapsed
        for frame,duration,dy in self.data['sequence']:
            if remaining<duration:
                break
            remaining-=duration
        sprite=self.data['frames'][frame]
        width,height=self.data['width'],self.data['height']
        scale=min(self.data['max_scale'],display.width//width,(display.height-32)//height)
        x0=(display.width-width*scale)//2
        y0=(display.height-24-height*scale)//2+dy
        background=self.data['background']
        display.fill(self.colors[background])
        for y,row in enumerate(sprite):
            start=0
            while start<len(row):
                key=row[start]
                end=start+1
                while end<len(row) and row[end]==key:
                    end+=1
                if key!=background:
                    self._rect(display,x0+start*scale,y0+y*scale,(end-start)*scale,scale,self.colors[key])
                start=end
        self.caption.draw(elapsed_ms,display,rgb(255,241,204))

    @staticmethod
    def _rect(display,x,y,width,height,color):
        right,bottom=min(display.width,x+width),min(display.height-24,y+height)
        x,y=max(0,x),max(0,y)
        if right>x and bottom>y:
            display.fill_rect(x,y,right-x,bottom-y,color)

    def exit(self):
        pass


# API-1 lifecycle entry; rendering and behavior above live in this package.
def _close(self):
    pass


def _configure(self, values):
    if not isinstance(values,dict) or set(values)!={'character'}:
        raise ValueError('Select a character')
    self.select_character(values['character'])
    return {'character':self.character}


def create(context, settings):
    scene=Character(store=context.library)
    selected=settings.get('character','santa')
    scene.initial_character=selected if selected in [i['id'] for i in context.library.catalog] else 'santa'
    if not hasattr(scene,'close'):
        Character.close=_close
    if not hasattr(scene,'configure'):
        Character.configure=_configure
    return scene
