"""Validate character JSON and rebuild the public checksum catalog."""
from pathlib import Path
import hashlib
import json
from character_data import validate, MAX_BYTES, MAX_CHARACTERS

ROOT=Path(__file__).resolve().parents[1]
items=[]
for path in sorted((ROOT/'downloadables/characters').glob('*.json')):
    if path.name=='catalog.json':
        continue
    raw=path.read_bytes()
    if len(raw)>MAX_BYTES:
        raise ValueError('File too large: '+path.name)
    data=validate(json.loads(raw),path.stem)
    items.append(dict(id=data['id'],name=data['name'],version=data.get('version',1),file='downloadables/characters/'+path.name,
                      sha256=hashlib.sha256(raw).hexdigest()))
if not 1<=len(items)<=MAX_CHARACTERS:
    raise ValueError('Catalog must contain 1–16 characters')
if not {'santa','rudolph','snowman'}.issubset({item['id'] for item in items}):
    raise ValueError('Keep the three protected starter characters')
(ROOT/'downloadables/characters'/'catalog.json').write_text(json.dumps(dict(schema=1,characters=items),indent=2)+'\n')
print('Validated and cataloged',len(items),'characters')
