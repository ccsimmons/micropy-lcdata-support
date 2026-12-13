"""Offline real-photo bird cards; the shared library owns verified downloads."""
import framebuf
from lib.st7789 import rgb

WHITE=rgb(245,245,245)
GRAY=rgb(155,170,178)
GREEN=rgb(150,215,135)


def wrap(text,width=16):
    lines=[];line=''
    for word in text.split():
        while len(word)>width:
            if line:lines.append(line);line=''
            lines.append(word[:width]);word=word[width:]
        candidate=(line+' '+word).strip()
        if len(candidate)>width:lines.append(line);line=word
        else:line=candidate
    if line:lines.append(line)
    return lines


def validate_card(card,item_id):
    if not isinstance(card,dict) or card.get('schema')!=1 or card.get('id')!=item_id:raise ValueError('Invalid bird card')
    for key in ('name','habitat','food','nesting','conservation'):
        value=card.get(key)
        if not isinstance(value,str) or not 1<=len(value)<=48 or not all(32<=ord(c)<127 for c in value):raise ValueError('Invalid bird '+key)
    image=card.get('image')
    if not isinstance(image,dict) or set(image)!={'path','width','height','encoding'} or image['path'] not in ('photo.rgb565',item_id+'.rgb565') or image['width']!=80 or image['height']!=80 or image['encoding']!='rgb565_be':raise ValueError('Invalid bird photo format')
    if not isinstance(card.get('credits'),dict) or not card['credits'].get('source') or not card['credits'].get('license'):raise ValueError('Bird credits missing')
    return card


class Birds:
    fixed_caption=True
    def __init__(self,context,settings):
        self.library=context.library
        self.bird=None;self.card=None;self.photo=None;self.buffer=None
        self.display='single';self.duration=30;self.elapsed=0;self.credit_elapsed=0;self.revision=-1;self.ids=[]
        self.refresh(select=False)
        selected=settings.get('bird')
        if selected not in self.ids:selected='northern_cardinal' if 'northern_cardinal' in self.ids else self.ids[0] if self.ids else None
        self.configure(dict(bird=selected,display=settings.get('display','single'),duration=settings.get('duration',30)))
    def refresh(self,select=True):
        if self.revision==self.library.revision:return
        self.ids=[item['id'] for item in self.library.catalog]
        self.revision=self.library.revision
        if self.bird not in self.ids:
            self.bird=None;self.card=None;self.photo=None;self.buffer=None
            if self.ids and select:self.select(self.ids[0])
    def select(self,item_id):
        card=validate_card(self.library.load(item_id),item_id)
        buffer=self.library.resource(item_id,card['image']['path'],mutable=True)
        if len(buffer)!=12800:raise ValueError('Invalid bird photo size')
        photo=framebuf.FrameBuffer(buffer,80,80,framebuf.RGB565)
        self.bird,self.card,self.buffer,self.photo=item_id,card,buffer,photo
        self.elapsed=0
    def configure(self,values):
        if not isinstance(values,dict) or not values or set(values)-{'bird','display','duration'}:raise ValueError('Invalid bird controls')
        display=values.get('display',self.display);duration=values.get('duration',self.duration);bird=values.get('bird',self.bird)
        if display not in ('single','cycle'):raise ValueError('Choose single or cycle')
        if type(duration) is not int or not 1<=duration<=3600:raise ValueError('Duration must be 1 to 3600 seconds')
        self.refresh()
        if bird is not None:
            if not isinstance(bird,str) or bird not in self.ids:raise ValueError('Select an installed bird')
            if bird!=self.bird or 'bird' in values:self.select(bird)
        elif self.ids:bird=self.ids[0];self.select(bird)
        self.display,self.duration,self.elapsed=display,duration,0
        return dict(bird=self.bird,display=self.display,duration=self.duration)
    def enter(self):self.refresh()
    def exit(self):pass
    def close(self):self.card=None;self.photo=None;self.buffer=None
    def snapshot(self):
        return dict(controls=[dict(key='display',label='Display',type='select',value=self.display,choices=[dict(value='single',label='One bird'),dict(value='cycle',label='Cycle installed birds')]),dict(key='duration',label='Seconds per bird',type='number',min=1,max=3600,value=self.duration)],details=dict(name=self.card['name'],credits=self.card['credits'],facts_source=self.card['facts_source'],conservation_system=self.card['conservation_system'],data_credit='Original LCData summaries; Wikipedia references; global IUCN conservation status',source_checked=self.card['source_checked']) if self.card else {},bird=self.bird,display=self.display,duration=self.duration)
    def update(self,elapsed_ms,display):
        self.refresh()
        self.elapsed+=max(0,int(elapsed_ms))
        self.credit_elapsed+=max(0,int(elapsed_ms))
        if self.display=='cycle' and self.ids and self.elapsed>=self.duration*1000:
            steps=self.elapsed//(self.duration*1000);remaining=self.elapsed%(self.duration*1000)
            index=self.ids.index(self.bird) if self.bird in self.ids else -1
            self.select(self.ids[(index+steps)%len(self.ids)]);self.elapsed=remaining
        display.fill(0)
        if self.card is None:
            display.text('BIRDS',47,78,WHITE)
            display.text('Download birds',11,104,GRAY)
            display.text('to get started',11,120,GRAY)
            return
        display.blit(self.photo,27,4)
        # Native 8x8 text, sixteen columns. Labels and values always stay readable.
        y=98
        for label,key in (('Name','name'),('Habitat','habitat'),('Food','food'),('Nesting','nesting'),('Conservation','conservation')):
            display.text(label+':',3,y,GREEN);y+=9
            for line in wrap(self.card[key]):
                display.text(line,3,y,WHITE);y+=9
        # Worst-case card content is publisher-validated to fit above this footer.
        author=self.card['credits']['author']
        parts=('Photo: '+author,'Photo: '+self.card['credits']['license'],'Data: Wikipedia')
        credit=parts[(self.credit_elapsed//8000)%len(parts)]
        credit=''.join(c if 32<=ord(c)<127 else '?' for c in credit)
        offset=max(0,(self.credit_elapsed%8000-1500)//300)
        offset=min(offset,max(0,len(credit)-16))
        display.text(credit[offset:offset+16],3,231,GRAY)



def create(context,settings):return Birds(context,settings)
