"""Create a new target-qualified release from real device heap reports.

Does not execute modules, alter old packages, publish, or guess missing results.
"""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
from content_data import validate_manifest, valid_id

ROOT=Path(__file__).resolve().parents[1]
TARGETS=('pico2w','xiao_esp32c5')
MIN_DURATION=180000
MIN_RESERVE=49152
PREFIX='LCDATA_MEMORY '
FIELDS={'schema','measurement','module','package_version','module_sha256','target','lcdata','firmware','scenario','duration_ms','required_ms','min_free_bytes','max_allocated_bytes','baseline_free_bytes','reserve_bytes','samples','frames','http_requests','last_http_ms','errors','memory_errors','network','status'}


def validate_report(data):
    if not isinstance(data,dict) or set(data)!=FIELDS:raise ValueError('Invalid memory report fields')
    if data['schema']!=1 or data['measurement']!='sampled-micropython-gc':raise ValueError('Expected on-device sampled heap report')
    if data['target'] not in TARGETS or not valid_id(data['module']) or not valid_id(data['scenario']):raise ValueError('Invalid report identity')
    for name in ('package_version','duration_ms','required_ms','min_free_bytes','max_allocated_bytes','baseline_free_bytes','reserve_bytes','samples','frames','http_requests','last_http_ms','errors','memory_errors'):
        if type(data[name]) is not int or data[name]<0:raise ValueError('Invalid report count: '+name)
    if data['package_version']<1 or data['samples']<1 or data['memory_errors']>data['errors']:raise ValueError('Invalid measurement counters')
    if data['required_ms']<MIN_DURATION or data['reserve_bytes']<MIN_RESERVE:raise ValueError('Benchmark policy is too lenient')
    if data['last_http_ms']>data['duration_ms']:raise ValueError('Invalid HTTP sample timing')
    if data['min_free_bytes']>data['baseline_free_bytes']:raise ValueError('Invalid heap low-water measurement')
    if not isinstance(data['module_sha256'],str) or len(data['module_sha256'])!=64 or any(c not in '0123456789abcdef' for c in data['module_sha256']):raise ValueError('Invalid package checksum')
    for name in ('lcdata','firmware'):
        value=data[name]
        if not isinstance(value,str) or not 1<=len(value)<=48 or any(c not in '0123456789abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ.+-' for c in value):raise ValueError('Invalid version label')
    if data['network'] not in ('ap','wifi','offline'):raise ValueError('Invalid network mode')
    failed=data['errors']>0 or data['min_free_bytes']<data['reserve_bytes']
    complete=data['duration_ms']>=data['required_ms'] and data['frames']>0 and data['http_requests']>=3 and data['network'] in ('ap','wifi') and data['duration_ms']-data['last_http_ms']<=10000
    expected='failed' if failed else 'passed' if complete else 'incomplete'
    if data['status']!=expected:raise ValueError('Report status does not match measurements')
    return data


def read_reports(path):
    text=Path(path).read_text()
    lines=[line[len(PREFIX):] for line in text.splitlines() if line.startswith(PREFIX)]
    if not lines:lines=[text]
    return [validate_report(json.loads(line)) for line in lines]


def decide(manifest,digest,reports):
    by_target={target:{} for target in TARGETS}
    for report in reports:
        validate_report(report)
        if (report['module'],report['package_version'],report['module_sha256'])!=(manifest['id'],manifest['version'],digest):raise ValueError('Report does not match exact source package')
        cases=by_target[report['target']]
        if report['scenario'] in cases:raise ValueError('Duplicate target/scenario report')
        cases[report['scenario']]=report
    pico,xiao=(by_target[target] for target in TARGETS)
    if not pico or set(pico)!=set(xiao):raise ValueError('Both boards need the same scenario coverage')
    if len({(r['lcdata'],r['firmware']) for r in reports})!=1:raise ValueError('Compare matching LCData and firmware versions')
    allowed=[]
    for target,cases in by_target.items():
        if any(r['status']=='incomplete' for r in cases.values()):raise ValueError('Incomplete benchmark; finish the case and exercise web admin')
        if any(r['errors']>r['memory_errors'] for r in cases.values()):raise ValueError('Resolve non-memory module errors before qualification')
        if all(r['status']=='passed' for r in cases.values()):allowed.append(target)
    if not allowed:raise ValueError('Neither board passed; fix the module before releasing')
    return allowed


def qualify(source,new_version,reports,root=ROOT):
    source=Path(source);root=Path(root)
    raw=(source/'manifest.json').read_bytes()
    manifest=validate_manifest(json.loads(raw),'modules')
    if source.name!=str(manifest['version']) or source.parent.name!=manifest['id']:raise ValueError('Invalid source package path')
    targets=decide(manifest,hashlib.sha256(raw).hexdigest(),reports)
    if targets==manifest['targets']:raise ValueError('Targets already match benchmark results; no release needed')
    if manifest['id'] in ('hal','weather','character') and set(targets)!=set(TARGETS):raise ValueError('Protected starter modules must support both boards; fix their memory usage')
    parent=root/'modules'/manifest['id']
    existing=[int(p.name) for p in parent.iterdir() if p.is_dir() and p.name.isdigit()]
    if new_version<=max(existing):raise ValueError('Use a new version above every existing package')
    for item in manifest['files']:
        path=source/item['path']
        if path.is_symlink() or not path.is_file():raise ValueError('Invalid source file')
        data=path.read_bytes()
        if len(data)!=item['bytes'] or hashlib.sha256(data).hexdigest()!=item['sha256']:raise ValueError('Source resource integrity failure')
    destination=parent/str(new_version)
    evidence=root/'benchmarks'/manifest['id']/str(new_version)
    if destination.exists() or evidence.exists():raise ValueError('Release or evidence path already exists')
    try:
        destination.mkdir()
        for item in manifest['files']:
            path=destination/item['path'];path.parent.mkdir(parents=True,exist_ok=True)
            shutil.copyfile(source/item['path'],path)
        manifest.update(version=new_version,targets=targets)
        (destination/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
        evidence.mkdir(parents=True)
        for report in reports:
            (evidence/(report['target']+'-'+report['scenario']+'.json')).write_text(json.dumps(report,indent=2)+'\n')
    except Exception:
        if destination.exists():shutil.rmtree(destination)
        if evidence.exists():shutil.rmtree(evidence)
        raise
    return destination


def validate_evidence(root=ROOT):
    root=Path(root);count=0
    evidence_root=root/'benchmarks'
    if not evidence_root.exists():return 0
    for folder in evidence_root.glob('*/*'):
        if not folder.is_dir() or not folder.name.isdigit():raise ValueError('Invalid benchmark evidence path')
        paths=list(folder.iterdir())
        if not paths or len(paths)>64 or any(p.suffix!='.json' or p.is_symlink() for p in paths):raise ValueError('Invalid benchmark evidence files')
        reports=[validate_report(json.loads(p.read_text())) for p in paths]
        first=reports[0]
        if any((r['module'],r['package_version'])!=(first['module'],first['package_version']) for r in reports):raise ValueError('Mixed source packages in evidence')
        if first['module']!=folder.parent.name:raise ValueError('Evidence module mismatch')
        source=root/'modules'/first['module']/str(first['package_version'])/'manifest.json'
        raw=source.read_bytes();manifest=validate_manifest(json.loads(raw),'modules')
        targets=decide(manifest,hashlib.sha256(raw).hexdigest(),reports)
        release=validate_manifest(json.loads((root/'modules'/first['module']/folder.name/'manifest.json').read_text()),'modules')
        if release['targets']!=targets or release['version']<=manifest['version']:raise ValueError('Release target list disagrees with benchmark evidence')
        expected=dict(manifest,version=release['version'],targets=targets)
        if release!=expected:raise ValueError('Release changed beyond measured source/target metadata; benchmark again')
        count+=len(reports)
    return count


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source',help='Existing modules/<id>/<version> directory')
    parser.add_argument('--new-version',required=True,type=int)
    parser.add_argument('--reports',required=True,nargs='+',help='JSON reports or USB logs containing LCDATA_MEMORY lines')
    args=parser.parse_args()
    reports=[report for path in args.reports for report in read_reports(path)]
    destination=qualify(args.source,args.new_version,reports)
    subprocess.run([sys.executable,str(ROOT/'tools/make_packages.py')],check=True)
    print('Created target-qualified release:',destination)
    print('Review source and evidence, run validation and core integration, then request publication.')


if __name__=='__main__':main()
