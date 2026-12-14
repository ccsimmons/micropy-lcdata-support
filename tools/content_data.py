"""Bounded support-package formats shared by publisher and MicroPython client."""
from character_data import valid_id, integer

CATEGORIES=('modules','themes')
MAX_FILE=65536
MAX_PACKAGE=262144
MAX_ITEMS=16
MAX_LIBRARY_ITEMS=100
MAX_CATALOG_BYTES=32768
MAX_REGISTRY_ITEMS=256
MAX_REGISTRY_BYTES=65536


def require(condition, message):
    if not condition:
        raise ValueError(message)


def relative_path(value):
    require(isinstance(value,str) and 1<=len(value)<=160, 'Invalid package path')
    require(all(part and part not in ('.','..') and not part.startswith('.') for part in value.split('/')), 'Invalid package path')
    require(all(c in 'abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789_./-' for c in value), 'Invalid package path')
    return value


def digest(value):
    require(isinstance(value,str) and len(value)==64 and all(c in '0123456789abcdef' for c in value), 'Invalid SHA-256')
    return value


def semver(value):
    require(isinstance(value,str) and len(value)<=24, 'Invalid API version')
    parts=value.split('.')
    require(len(parts)==3 and all(p.isdigit() and len(p)<=5 for p in parts), 'Invalid API version')
    return tuple(int(p) for p in parts)


def validate_catalog(data, category):
    require(package_category(category), 'Unknown category')
    require(isinstance(data,dict) and set(data)=={'schema','revision','category','items'}, 'Invalid content catalog')
    require(type(data['schema']) is int and data['schema']==1 and data['category']==category and integer(data['revision'],1,65535), 'Unsupported content catalog')
    require(isinstance(data['items'],list) and len(data['items'])<=(MAX_ITEMS if category in CATEGORIES else MAX_LIBRARY_ITEMS), 'Catalog too large')
    seen=set()
    for item in data['items']:
        require(isinstance(item,dict) and set(item)=={'id','name','version','manifest','sha256'}, 'Invalid catalog item')
        require(valid_id(item['id']) and item['id'] not in seen and integer(item['version'],1,65535), 'Invalid content identity')
        require(isinstance(item['name'],str) and 1<=len(item['name'])<=48 and all(32<=ord(c)<=126 for c in item['name']), 'Invalid content name')
        require(item['manifest']==package_prefix(category)+'/'+item['id']+'/'+str(item['version'])+'/manifest.json', 'Invalid manifest location')
        digest(item['sha256'])
        seen.add(item['id'])
    return data


def validate_compatibility(data,catalog):
    """Optional discovery metadata bound to every exact catalog manifest hash."""
    require(isinstance(data,dict) and set(data)=={'schema','revision','category','items'}, 'Invalid compatibility metadata')
    require(type(data['schema']) is int and data['schema']==1 and data['category']==catalog['category'] and data['revision']==catalog['revision'], 'Stale compatibility metadata')
    require(isinstance(data['items'],list) and len(data['items'])==len(catalog['items']), 'Incomplete compatibility metadata')
    expected={item['id']:item for item in catalog['items']};seen=set()
    for item in data['items']:
        require(isinstance(item,dict) and set(item)=={'id','version','sha256','targets','min_lcdata','capabilities'}, 'Invalid compatibility item')
        prior=expected.get(item['id'])
        require(prior is not None and item['id'] not in seen and item['version']==prior['version'] and item['sha256']==prior['sha256'], 'Compatibility manifest mismatch')
        require(isinstance(item['targets'],list) and 1<=len(item['targets'])<=2 and len(set(item['targets']))==len(item['targets']) and all(t in ('pico2w','xiao_esp32c5') for t in item['targets']), 'Invalid compatibility targets')
        semver(item['min_lcdata'])
        require(isinstance(item['capabilities'],list) and len(item['capabilities'])<=16 and all(valid_id(c) for c in item['capabilities']), 'Invalid compatibility capabilities')
        seen.add(item['id'])
    return data


def validate_manifest(data, category, expected=None):
    fields={'schema','category','id','name','description','author','version','api','min_lcdata','targets','capabilities','dependencies','entry','files'}
    require(isinstance(data,dict) and set(data) in (fields,fields|{'library'}), 'Invalid package manifest')
    require(type(data['schema']) is int and data['schema']==1 and data['category']==category and package_category(category), 'Unsupported package schema')
    require(valid_id(data['id']) and integer(data['version'],1,65535) and type(data['api']) is int and data['api']==1, 'Unsupported package API')
    for key,limit in (('name',48),('description',256),('author',64)):
        require(isinstance(data[key],str) and 1<=len(data[key])<=limit and all(32<=ord(c)<=126 for c in data[key]), 'Invalid package '+key)
    semver(data['min_lcdata'])
    require(isinstance(data['targets'],list) and 1<=len(data['targets'])<=2 and len(set(data['targets']))==len(data['targets']) and all(t in ('pico2w','xiao_esp32c5') for t in data['targets']), 'Invalid package targets')
    require(isinstance(data['capabilities'],list) and len(data['capabilities'])<=8 and all(valid_id(c) for c in data['capabilities']), 'Invalid capabilities')
    require(data['dependencies']==[], 'Package dependencies are not supported in API 1')
    require(isinstance(data['files'],list) and 1<=len(data['files'])<=16, 'Invalid package files')
    paths=set()
    total=0
    for item in data['files']:
        require(isinstance(item,dict) and set(item)=={'path','bytes','sha256'}, 'Invalid package file')
        path=relative_path(item['path'])
        require(path not in paths and path!='manifest.json' and integer(item['bytes'],1,MAX_FILE), 'Invalid package size/path')
        digest(item['sha256'])
        paths.add(path)
        total+=item['bytes']
    require(total<=MAX_PACKAGE and data['entry'] in paths, 'Invalid package entry/total size')
    suffixes=('.py',) if category=='modules' else ('.json',) if category=='themes' else ('.py','.json')
    require(data['entry'].endswith(suffixes), 'Invalid package entry type')
    if category=='themes':
        require(all(not p.endswith(('.py','.mpy')) for p in paths), 'Themes must not contain executable code')
    if 'library' in data:
        require(category=='modules', 'Only modules declare libraries')
        validate_library(data['library'])
        require(all(item['entry'] in paths for item in data['library'].get('bundled',[])), 'Undeclared bundled entry')
    if expected is not None:
        require(all(data[k]==expected[k] for k in ('id','name','version')), 'Catalog/manifest mismatch')
    return data


def compatibility(manifest,target,capabilities,version):
    if target not in manifest['targets']:
        return 'Unsupported hardware target'
    if semver(version)<semver(manifest['min_lcdata']):
        return 'Requires LCData '+manifest['min_lcdata']
    missing=[c for c in manifest['capabilities'] if c not in capabilities]
    return 'Missing capabilities: '+', '.join(missing) if missing else None


def validate_theme(data):
    require(isinstance(data,dict) and set(data)=={'schema','palette','text','display','modules'}, 'Invalid theme')
    require(type(data['schema']) is int and data['schema']==1, 'Unsupported theme schema')
    palette=data['palette']
    require(isinstance(palette,dict) and {'background','foreground'}<=set(palette) and len(palette)<=16, 'Invalid theme palette')
    for key,value in palette.items():
        require(valid_id(key) and isinstance(value,str) and len(value)==7 and value[0]=='#' and all(c in '0123456789abcdefABCDEF' for c in value[1:]), 'Invalid theme color')
    require(isinstance(data['text'],dict) and set(data['text'])=={'scale'} and integer(data['text']['scale'],1,1), 'Invalid text style')
    require(isinstance(data['display'],dict) and set(data['display'])=={'border'} and type(data['display']['border']) is bool, 'Invalid display style')
    require(isinstance(data['modules'],list) and 1<=len(data['modules'])<=16 and all(valid_id(m) for m in data['modules']), 'Invalid theme compatibility')
    return data


def package_category(category):
    # Character schema 1 retains its data-only wire format, not executable packages.
    return valid_id(category) and category not in ('characters','settings','installed')


def validate_library(data):
    require(isinstance(data,dict) and set(data) in ({'id','name','format','selection','default'},{'id','name','format','selection','default','bundled'}), 'Invalid module library')
    require(valid_id(data['id']) and data['id'] not in ('modules','themes','settings','installed'), 'Invalid library ID')
    require(isinstance(data['name'],str) and 1<=len(data['name'])<=48 and all(32<=ord(c)<=126 for c in data['name']), 'Invalid library name')
    require(data['format'] in ('character_v1','python_v1','json_v1'), 'Unsupported library format')
    require(valid_id(data['selection']) and valid_id(data['default']), 'Invalid library selection')
    require((data['id']=='characters')==(data['format']=='character_v1'), 'Character format/endpoint mismatch')
    if 'bundled' in data:
        require(data['format']=='json_v1' and isinstance(data['bundled'],list) and 1<=len(data['bundled'])<=8, 'Invalid bundled library')
        seen=set()
        for item in data['bundled']:
            require(isinstance(item,dict) and set(item)=={'id','name','entry'}, 'Invalid bundled item')
            require(valid_id(item['id']) and item['id'] not in seen, 'Invalid bundled ID')
            seen.add(item['id'])
            require(isinstance(item['name'],str) and 1<=len(item['name'])<=48 and all(32<=ord(c)<127 for c in item['name']), 'Invalid bundled name')
            require(relative_path(item['entry']).endswith('.json'), 'Invalid bundled entry')
        require(data['default'] in seen, 'Default must be bundled')
    return data


def package_prefix(category):
    require(package_category(category), 'Unknown package category')
    return category if category in CATEGORIES else 'downloadables/'+category


def validate_library_package(manifest,definition):
    require(manifest['category']==definition['id'], 'Library package/category mismatch')
    require(manifest['id'] not in [item['id'] for item in definition.get('bundled',[])], 'Bundled content cannot be replaced by a download')
    suffix='.json' if definition['format']=='json_v1' else '.py'
    require(manifest['entry'].endswith(suffix), 'Library entry/format mismatch')
    if suffix=='.json':require(all(not f['path'].endswith(('.py','.mpy')) for f in manifest['files']), 'JSON libraries must not contain executable code')
    return manifest
