"""Publisher-only: acquire licensed Wikimedia photos; create reviewed bird packages.

Uses original short fact labels from species.tsv. Wikipedia revision URLs identify
fact references and the global IUCN status source; each photograph retains its
own Commons author/license. No Cornell text or photographs are redistributed.
Requires Pillow in the publisher environment, never on the display.
"""
from pathlib import Path
import concurrent.futures
import hashlib
import html
import io
import json
import re
import subprocess
import time
import urllib.parse
import urllib.request
from PIL import Image,ImageOps,ImageDraw

ROOT=Path(__file__).resolve().parents[2]
CACHE=Path('/tmp/lcdata-bird-sources');CACHE.mkdir(exist_ok=True)
AGENT='LCDataBirdCards/0.1 (https://github.com/ccsimmons/micropy-lcdata-support; educational bird cards)'

def fetch(url):
    key=hashlib.sha256(url.encode()).hexdigest();path=CACHE/key
    if path.exists():return path.read_bytes()
    for attempt in range(4):
        try:
            with urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':AGENT}),timeout=40) as response:raw=response.read()
            path.write_bytes(raw);return raw
        except Exception:
            if attempt==3:raise
            time.sleep(1+attempt)

def api(host,**params):
    return json.loads(fetch('https://'+host+'/w/api.php?'+urllib.parse.urlencode(dict(action='query',format='json',formatversion=2,**params))))

def plain(value):return html.unescape(re.sub('<[^>]+>','',value or '')).strip()
def value(metadata,key):return plain(metadata.get(key,{}).get('value',''))
def put(path,raw):
    old=subprocess.run(['git','show','HEAD:'+path.relative_to(ROOT).as_posix()],cwd=ROOT,capture_output=True)
    if old.returncode==0 and old.stdout!=raw:raise ValueError('Published bird versions are immutable: '+str(path))
    path.write_bytes(raw)

def write(path,data):put(path,(json.dumps(data,ensure_ascii=True,indent=2)+'\n').encode())

rows=[line.split('|') for line in (ROOT/'tools/birds/species.tsv').read_text().splitlines()]
assert len(rows)==100
pages={}
for start in range(0,100,20):
    batch=rows[start:start+20]
    result=api('en.wikipedia.org',titles='|'.join(row[1] for row in batch),redirects=1,prop='pageimages|revisions',piprop='name',rvprop='ids|timestamp|content',rvslots='main')
    found={p['title']:p for p in result['query']['pages']}
    aliases={i['from']:i['to'] for i in result['query'].get('redirects',[])}
    for row in batch:
        title=aliases.get(row[1],row[1]);pages[row[0]]=found[title]
PHOTO_OVERRIDES={'Painted Bunting':'Passerina ciris ciris, Corkscrew Swamp, Florida 1.jpg'}
photos={}
for start in range(0,100,20):
    batch=rows[start:start+20]
    titles=['File:'+PHOTO_OVERRIDES.get(row[0],pages[row[0]]['pageimage']) for row in batch]
    result=api('commons.wikimedia.org',titles='|'.join(titles),prop='imageinfo',iiprop='url|extmetadata|mime|size',iiurlwidth=320)
    found={p['title']:p for p in result['query']['pages']}
    aliases={i['from']:i['to'] for i in result['query'].get('normalized',[])}
    for row,title in zip(batch,titles):photos[row[0]]=found[aliases.get(title,title)]

STATUS={'LC':'Low Concern','NT':'Near Threatened','VU':'Vulnerable','EN':'Endangered','CR':'Critically Endangered','DD':'Data Deficient','NE':'Not Evaluated'}

def build(row):
    name,title,habitat,food,nesting=row;page=pages[name];info=photos[name]['imageinfo'][0];meta=info['extmetadata']
    license=value(meta,'LicenseShortName');license_url=value(meta,'LicenseUrl')
    if license_url.startswith('//'):license_url='https:'+license_url
    if license_url.startswith('http://'):license_url='https://'+license_url[7:]
    if not (license.startswith(('CC BY','CC0','Public domain','PDM')) or value(meta,'Copyrighted')=='False'):
        raise ValueError('Review photo license: '+name+' '+license)
    if any(term in license for term in ('-NC','-ND')):raise ValueError('Restricted photo '+name)
    if info['mime'] not in ('image/jpeg','image/png'):raise ValueError('Expected photograph: '+name)
    revision=page['revisions'][0];text=revision['slots']['main']['content']
    status=re.search(r'^\s*\|\s*status\s*=\s*([A-Z]{2})\b',text,re.M)
    if not status or status[1] not in STATUS:raise ValueError('Review conservation status: '+name)
    photo=Image.open(io.BytesIO(fetch(info.get('thumburl',info['url'])))).convert('RGB')
    square=ImageOps.fit(photo,(80,80),method=Image.Resampling.LANCZOS,centering=(.5,.2 if name in ('Blue Grosbeak','White-breasted Nuthatch','Red-winged Blackbird') else .5))
    pixels=bytearray()
    for red,green,blue in square.get_flattened_data():
        color=((red&248)<<8)|((green&252)<<3)|(blue>>3);pixels.extend((color>>8,color&255))
    bird_id=re.sub('[^a-z0-9]+','_',name.lower()).strip('_')
    package=ROOT/'downloadables/birds'/bird_id/'1';package.mkdir(parents=True,exist_ok=True)
    put(package/'photo.rgb565',pixels)
    credits=dict(author=value(meta,'Attribution') or value(meta,'Artist'),license=license,license_url=license_url or 'https://creativecommons.org/publicdomain/mark/1.0/',source=info['descriptionurl'],original=info['url'],modifications='Cropped to a square and resized to 80x80; converted to RGB565; photograph unretouched.')
    record=dict(schema=1,id=bird_id,name=name,habitat=habitat,food=food,nesting=nesting,conservation=STATUS[status[1]],conservation_system='IUCN global status',image=dict(path='photo.rgb565',width=80,height=80,encoding='rgb565_be'),credits=credits,facts_source='https://en.wikipedia.org/w/index.php?oldid='+str(revision['revid']),source_checked='2026-12-13')
    write(package/'bird.json',record)
    files=[]
    for path in (package/'bird.json',package/'photo.rgb565'):
        raw=path.read_bytes();files.append(dict(path=path.name,bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest()))
    manifest=dict(schema=1,category='birds',id=bird_id,name=name,description='Photo and concise bird facts, with source and image attribution.',author='LCData contributors',version=1,api=1,min_lcdata='0.4.0',targets=['pico2w','xiao_esp32c5'],capabilities=['display_135x240'],dependencies=[],entry='bird.json',files=files)
    write(package/'manifest.json',manifest)
    return name,square,credits

results=[];errors=[]
with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:
    futures={pool.submit(build,row):row[0] for row in rows}
    for future in concurrent.futures.as_completed(futures):
        try:results.append(future.result())
        except Exception as error:errors.append((futures[future],str(error)))
        if (len(results)+len(errors))%10==0:print('Processed',len(results)+len(errors),'birds;',len(errors),'requiring review',flush=True)
if errors:
    print(json.dumps(errors,indent=2));raise SystemExit(1)
# Publisher-only contact sheets permit inspection of every square crop.
for start in (0,50):
    sheet=Image.new('RGB',(800,650),'#202020');draw=ImageDraw.Draw(sheet)
    for index,(name,photo,credit) in enumerate(sorted(results)[start:start+50]):
        x=(index%10)*80;y=(index//10)*130;sheet.paste(photo,(x,y));words=name.split();line='';yy=y+82
        for word in words:
            if len(line+' '+word)>12:draw.text((x+1,yy),line,fill='white');yy+=12;line=word
            else:line=(line+' '+word).strip()
        draw.text((x+1,yy),line,fill='white')
    sheet.save('/tmp/lcdata-birds-'+str(start//50+1)+'.png')
print('Built',len(results),'licensed real-photo cards',flush=True)
