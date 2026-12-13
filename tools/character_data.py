"""Bounded JSON character format; never imports or executes downloaded code."""
MAX_BYTES = 49152
MAX_CHARACTERS = 16
BUILTINS = ('santa', 'rudolph', 'snowman')


def valid_id(value):
    return isinstance(value, str) and 1 <= len(value) <= 32 and all(c in 'abcdefghijklmnopqrstuvwxyz0123456789_' for c in value)


def integer(value, low, high):
    return type(value) is int and low <= value <= high


def color(value):
    return isinstance(value, (list, tuple)) and len(value) == 3 and all(integer(v, 0, 255) for v in value)


def validate(data, expected_id=None):
    fields = {'schema','id','name','width','height','palette','background','frames','sequence','max_scale','caption','palette_cycle'}
    if not isinstance(data, dict) or set(data) - {'version'} != fields or type(data['schema']) is not int or data['schema'] != 1:
        raise ValueError('Unsupported character format')
    if not integer(data.get('version',1),1,65535):
        raise ValueError('Invalid character version')
    if not valid_id(data['id']) or (expected_id is not None and data['id'] != expected_id):
        raise ValueError('Invalid character ID')
    if not isinstance(data['name'], str) or not 1 <= len(data['name']) <= 32 or any(not 32 <= ord(c) <= 126 for c in data['name']):
        raise ValueError('Invalid character name')
    width, height = data['width'], data['height']
    if not integer(width, 1, 64) or not integer(height, 1, 64) or not integer(data['max_scale'], 1, 5):
        raise ValueError('Invalid character dimensions')
    palette = data['palette']
    if not isinstance(palette, dict) or not 1 <= len(palette) <= 32 or any(not isinstance(k,str) or len(k)!=1 or not 33<=ord(k)<=126 or not color(v) for k,v in palette.items()):
        raise ValueError('Invalid character palette')
    if not isinstance(data['background'], str) or data['background'] not in palette:
        raise ValueError('Invalid background')
    frames = data['frames']
    if not isinstance(frames,list) or not 1<=len(frames)<=8 or width*height*len(frames)>16384:
        raise ValueError('Too many character pixels')
    for frame in frames:
        if not isinstance(frame,list) or len(frame)!=height or any(not isinstance(row,str) or len(row)!=width or any(c not in palette for c in row) for row in frame):
            raise ValueError('Invalid character frame')
    sequence=data['sequence']
    if not isinstance(sequence,list) or not 1<=len(sequence)<=32:
        raise ValueError('Invalid animation sequence')
    for step in sequence:
        if not isinstance(step,list) or len(step)!=3 or not integer(step[0],0,len(frames)-1) or not integer(step[1],40,10000) or not integer(step[2],-4,4):
            raise ValueError('Invalid animation timing')
    caption=data['caption']
    if not isinstance(caption,dict) or set(caption)!={'text','scroll','speed'} or not isinstance(caption['text'],str) or len(caption['text'])>128 or any(not 32<=ord(c)<=126 for c in caption['text']) or type(caption['scroll']) is not bool or not integer(caption['speed'],1,120):
        raise ValueError('Invalid default caption')
    cycle=data['palette_cycle']
    if cycle is not None:
        if not isinstance(cycle,dict) or set(cycle)!={'key','colors','durations'} or not isinstance(cycle['key'],str) or cycle['key'] not in palette:
            raise ValueError('Invalid palette cycle')
        if not isinstance(cycle['colors'],list) or not 1<=len(cycle['colors'])<=8 or not all(color(v) for v in cycle['colors']):
            raise ValueError('Invalid palette cycle colors')
        if not isinstance(cycle['durations'],list) or len(cycle['durations'])!=len(cycle['colors']) or not all(integer(v,40,10000) for v in cycle['durations']):
            raise ValueError('Invalid palette cycle timing')
    return data


def validate_catalog(data):
    if not isinstance(data,dict) or set(data)!={'schema','characters'} or type(data['schema']) is not int or data['schema']!=1:
        raise ValueError('Unsupported catalog')
    items=data['characters']
    if not isinstance(items,list) or not 1<=len(items)<=MAX_CHARACTERS:
        raise ValueError('Invalid catalog size')
    seen=set()
    for item in items:
        if not isinstance(item,dict) or set(item)-{'version'}!={'id','name','file','sha256'} or not valid_id(item['id']) or item['id'] in seen:
            raise ValueError('Invalid catalog entry')
        if not integer(item.get('version',1),1,65535):
            raise ValueError('Invalid catalog version')
        seen.add(item['id'])
        if item['file']!='downloadables/characters/'+item['id']+'.json' or not isinstance(item['name'],str) or not 1<=len(item['name'])<=32:
            raise ValueError('Invalid catalog file')
        digest=item['sha256']
        if not isinstance(digest,str) or len(digest)!=64 or any(c not in '0123456789abcdef' for c in digest):
            raise ValueError('Invalid catalog checksum')
    return data
