"""Validate versioned packages and generate independent category catalogs."""
from pathlib import Path
import hashlib
import json
import sys
from content_data import validate_manifest, validate_catalog, validate_theme, validate_library_package, validate_compatibility

ROOT=Path(__file__).resolve().parents[1]
check='--check' in sys.argv
libraries=json.loads((ROOT/'downloadables/catalog.json').read_text())['libraries']
for category,folder in [('modules',ROOT/'modules'),('themes',ROOT/'themes')]+[(i['id'],ROOT/'downloadables'/i['id']) for i in libraries if i['format']!='character_v1']:
    path=folder/'catalog.json'
    previous=validate_catalog(json.loads(path.read_text()),category)
    old={i['manifest']:i for i in previous['items']}
    entries=[]
    for source in sorted(folder.glob('*/*/manifest.json')):
        manifest=validate_manifest(json.loads(source.read_text()),category)
        if category not in ('modules','themes'):
            definition=next(i for i in libraries if i['id']==category)
            validate_library_package(manifest,definition)
        if source.parent.name!=str(manifest['version']) or source.parent.parent.name!=manifest['id']:
            raise ValueError('Package location does not match identity')
        for item in manifest['files']:
            file=source.parent/item['path']
            if file.is_symlink() or not file.is_file():
                raise ValueError('Invalid package file')
            raw=file.read_bytes()
            if len(raw)!=item['bytes'] or hashlib.sha256(raw).hexdigest()!=item['sha256']:
                raise ValueError('Update manifest size/checksum after changing '+str(file))
            if file.suffix=='.py':
                compile(raw,str(file),'exec')
        if category=='themes':
            validate_theme(json.loads((source.parent/manifest['entry']).read_text()))
        relative=source.relative_to(ROOT).as_posix()
        digest=hashlib.sha256(source.read_bytes()).hexdigest()
        if relative in old and old[relative]['sha256']!=digest:
            raise ValueError('Published version path is immutable; create a new package version')
        entries.append(dict(id=manifest['id'],name=manifest['name'],version=manifest['version'],manifest=relative,sha256=digest))
    # Catalog exposes newest version per ID; older package paths remain for rollback.
    latest={}
    for item in entries:
        if item['id'] not in latest or latest[item['id']]['version']<item['version']:
            latest[item['id']]=item
    items=sorted(latest.values(),key=lambda i:i['id'])
    changed=items!=previous['items']
    data=dict(schema=1,revision=previous['revision']+(1 if changed else 0),category=category,items=items)
    validate_catalog(data,category)
    if check:
        if changed: raise ValueError('Catalog out of date: '+category)
    else:
        path.write_text(json.dumps(data,indent=2)+'\n')
    if category=='modules':
        details=[]
        for item in items:
            manifest=json.loads((ROOT/item['manifest']).read_text())
            details.append(dict(id=item['id'],version=item['version'],sha256=item['sha256'],targets=manifest['targets'],min_lcdata=manifest['min_lcdata'],capabilities=manifest['capabilities']))
        metadata=dict(schema=1,revision=data['revision'],category=category,items=details)
        validate_compatibility(metadata,data)
        compatibility_path=folder/'compatibility.json'
        if check:
            if not compatibility_path.exists() or json.loads(compatibility_path.read_text())!=metadata:raise ValueError('Compatibility metadata out of date')
        else:compatibility_path.write_text(json.dumps(metadata,indent=2)+'\n')
    print('Validated',category,len(entries),'versions;',len(items),'catalog entries')
