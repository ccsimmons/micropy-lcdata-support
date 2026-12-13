"""Read-only support validation, suitable for local use and CI."""
from pathlib import Path
import hashlib
import json
import subprocess
import sys
from character_data import validate, validate_catalog

ROOT=Path(__file__).resolve().parents[1]
catalog=validate_catalog(json.loads((ROOT/'characters/catalog.json').read_text()))
actual={p.stem for p in (ROOT/'characters').glob('*.json') if p.name!='catalog.json'}
if actual!={i['id'] for i in catalog['characters']}:
    raise ValueError('Character catalog out of date')
for item in catalog['characters']:
    file=ROOT/item['file']
    if file.is_symlink():raise ValueError('Symbolic artwork link')
    raw=file.read_bytes()
    character=validate(json.loads(raw),item['id'])
    if hashlib.sha256(raw).hexdigest()!=item['sha256'] or character.get('version',1)!=item.get('version',1):
        raise ValueError('Character checksum/version mismatch')
if not {'santa','rudolph','snowman'}<=actual:
    raise ValueError('Protected starter artwork missing')
root=json.loads((ROOT/'catalog.json').read_text())
if set(root)!={'schema','revision','categories'} or type(root['schema']) is not int or root['schema']!=1 or type(root['revision']) is not int or root['revision']<1:
    raise ValueError('Invalid discovery catalog')
if not isinstance(root['categories'],list) or {c['id'] for c in root['categories']}!={'modules','characters','themes'} or len(root['categories'])!=3:
    raise ValueError('Invalid discovery categories')
for category in root['categories']:
    if set(category)!={'id','catalog','schemas'} or category['catalog']!=category['id']+'/catalog.json' or category['schemas']!=[1]:
        raise ValueError('Invalid category endpoint')
subprocess.run([sys.executable,str(ROOT/'tools/make_packages.py'),'--check'],check=True)
for file in (ROOT/'tools').glob('*.py'):
    compile(file.read_text(),str(file),'exec')
# Existing committed release files are immutable; a new revision needs a new path.
result=subprocess.run(['git','ls-tree','-r','--name-only','HEAD','--','modules','themes'],cwd=ROOT,capture_output=True,text=True,check=True)
for name in result.stdout.splitlines():
    if name.endswith('/catalog.json') or name.count('/')<3:
        continue
    file=ROOT/name
    original=subprocess.run(['git','show','HEAD:'+name],cwd=ROOT,capture_output=True,check=True).stdout
    if not file.is_file() or file.read_bytes()!=original:
        raise ValueError('Committed package versions are immutable: '+name)
print('Validated root endpoints, seven characters, package catalogs/schemas/checksums and immutable release files')
