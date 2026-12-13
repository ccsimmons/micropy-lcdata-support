"""Original compact city silhouettes, rendered without an extra framebuffer."""
import math
from lib.st7789 import rgb

GOLD=rgb(255,204,95)
INK=rgb(15,22,40)
EDGE=rgb(58,73,104)
LIGHT=rgb(255,235,164)


def validate_city(data,item_id):
    if not isinstance(data,dict) or set(data)!={'schema','id','name','landmark','buildings'} or data['schema']!=1 or data['id']!=item_id:raise ValueError('Invalid city')
    if not isinstance(data['name'],str) or not 1<=len(data['name'])<=16 or not all(32<=ord(c)<127 for c in data['name']):raise ValueError('Invalid city name')
    if data['landmark'] not in ('wheel','antennas','spire','palms','eiffel','clock'):raise ValueError('Unknown landmark')
    buildings=data['buildings']
    if not isinstance(buildings,list) or not 1<=len(buildings)<=16:raise ValueError('Invalid buildings')
    for building in buildings:
        if not isinstance(building,list) or len(building)!=3 or any(type(n) is not int for n in building):raise ValueError('Invalid building')
        x,w,h=building
        if not 0<=x<135 or not 5<=w<=35 or x+w>135 or not 10<=h<=125:raise ValueError('Building outside scene')
    return data


class Skylines:
    fixed_caption=True
    def __init__(self,context,settings):
        self.library=context.library;self.city=None;self.card=None;self.elapsed=0;self.revision=-1
        self.configure({'city':settings.get('city','atlanta')})
    def configure(self,values):
        if not isinstance(values,dict) or set(values)!={'city'} or not isinstance(values['city'],str):raise ValueError('Select a city')
        ids=[item['id'] for item in self.library.catalog]
        city=values['city']
        if city not in ids:
            if self.city is not None:raise ValueError('Select an installed city')
            city='atlanta'
        card=validate_city(self.library.load(city),city)
        self.city,self.card,self.elapsed,self.revision=city,card,0,self.library.revision
        return {'city':city}
    def enter(self):pass
    def exit(self):pass
    def close(self):self.card=None
    def snapshot(self):return {'city':self.city}
    def wheel(self,d,cx,cy,r):
        phase=self.elapsed/7000
        for i in range(16):
            a=i*math.pi/8+phase;b=a+math.pi/8
            x,y=int(cx+r*math.cos(a)),int(cy+r*math.sin(a))
            d.line(x,y,int(cx+r*math.cos(b)),int(cy+r*math.sin(b)),GOLD)
            if i%2==0:d.line(cx,cy,x,y,EDGE)
            d.fill_rect(x-1,y-1,3,3,LIGHT)
        d.line(cx,cy,cx-8,194,EDGE);d.line(cx,cy,cx+8,194,EDGE)
    def landmark(self,d):
        kind=self.card['landmark'];blink=GOLD if (self.elapsed//650)%2 else rgb(255,80,90)
        if kind=='wheel':
            # Bank of America Plaza crown, Westin cylinder and SkyView wheel.
            d.line(58,76,66,60,GOLD);d.line(66,60,73,76,GOLD);d.line(66,60,66,49,blink)
            d.fill_rect(100,99,14,3,EDGE);self.wheel(d,29,165,22)
        elif kind=='antennas':
            # Willis Tower's stepped bundled tubes and twin antennas.
            d.fill_rect(43,69,8,15,INK);d.fill_rect(60,69,8,22,INK)
            d.line(49,69,49,48,LIGHT);d.line(62,69,62,48,LIGHT)
            d.pixel(49,47,blink);d.pixel(62,47,blink)
            for y in range(91,185,18):
                d.line(92,y,110,y+18,EDGE);d.line(110,y,92,y+18,EDGE)
        elif kind=='spire':
            # Empire State setbacks and blinking mast; Chrysler crown.
            d.fill_rect(45,66,16,9,INK);d.fill_rect(49,56,8,10,EDGE)
            d.line(53,56,53,34,LIGHT);d.fill_rect(52,32,3,3,blink)
            for i in range(4):d.line(91+i*2,93-i*5,107-i*2,93-i*5,GOLD)
            d.line(99,78,99,65,LIGHT)
        elif kind=='eiffel':
            # Open lattice Eiffel Tower with broad splayed legs.
            for side in (-1,1):
                d.line(67,60,67+side*10,135,GOLD);d.line(67+side*10,135,67+side*30,186,GOLD)
                d.line(67+side*4,97,67+side*17,184,EDGE)
            for y,half in ((104,7),(135,13),(164,23),(179,29)):
                d.line(67-half,y,67+half,y,GOLD)
            for y in range(112,175,13):
                half=8+(y-112)//3;d.line(67-half,y,67+half,y+10,EDGE);d.line(67+half,y,67-half,y+10,EDGE)
            d.line(67,60,67,45,LIGHT);d.pixel(67,44,blink)
            d.fill_rect(63,173,9,14,rgb(27,39,60))
        elif kind=='clock':
            # Elizabeth Tower clock and London Eye.
            d.fill_rect(6,94,15,93,INK);d.line(6,94,13,79,GOLD);d.line(13,79,20,94,GOLD)
            d.fill_rect(9,99,9,9,LIGHT);d.line(13,103,13,100,INK);d.line(13,103,16,104,INK)
            d.line(13,79,13,69,blink);self.wheel(d,105,153,23)
        else:
            # US Bank Tower crown, hillside HOLLYWOOD sign and foreground palms.
            d.fill_rect(44,80,18,5,GOLD);d.fill_rect(48,74,10,6,EDGE)
            d.text('HOLLYWOOD',31,48,LIGHT)
            sway=int(math.sin(self.elapsed/1300)*2)
            for x in (11,123):
                d.line(x,192,x+sway,158,GOLD)
                for dx,dy in ((-10,0),(-8,-5),(0,-8),(8,-5),(10,0)):
                    d.line(x+sway,158,x+dx+sway,158+dy,EDGE)
    def update(self,elapsed_ms,display):
        if self.library.revision!=self.revision:
            ids=[i['id'] for i in self.library.catalog]
            self.configure({'city':self.city if self.city in ids else 'atlanta'})
        self.elapsed=(self.elapsed+max(0,int(elapsed_ms)))%420000
        # Twilight sky and deterministic stars; constant bounded drawing work.
        for y in range(0,195,15):display.fill_rect(0,y,135,15,rgb(9+y//12,15+y//10,35+y//8))
        for i in range(24):
            x=(i*47+7)%135;y=(i*29+11)%110
            display.pixel(x,y,rgb(100,120,160) if (i+self.elapsed//900)%5 else LIGHT)
        display.fill_rect(111,22,9,9,rgb(218,216,179))
        for n,(x,w,h) in enumerate(self.card['buildings']):
            display.fill_rect(x,187-h,w,h,INK);display.line(x,187-h,x+w-1,187-h,EDGE)
            for row,y in enumerate(range(192-h,183,8)):
                for col,xx in enumerate(range(x+3,x+w-2,5)):
                    if (row*7+col*3+n+self.elapsed//4000)%7<4:display.fill_rect(xx,y,2,3,LIGHT)
        self.landmark(display)
        display.fill_rect(0,195,135,45,rgb(7,13,24))
        for i in range(12):
            x=(i*19+self.elapsed//180)%135;y=198+(i%3)*3
            display.line(x,y,min(x+7,134),y,rgb(65,87,113))
        # Tiny moving riverfront traffic.
        car=(self.elapsed//65)%150-10
        left=max(0,car);right=min(135,car+6)
        if right>left:display.fill_rect(left,190,right-left,2,LIGHT)
        name=self.card['name'];display.text(name.upper(),(135-len(name)*8)//2,217,LIGHT)


def create(context,settings):return Skylines(context,settings)
