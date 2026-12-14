"""Synthetic reports test policy only; these are not board measurements."""
import hashlib
import json
from pathlib import Path
import tempfile
import unittest
from qualify_module import decide,qualify,validate_report,validate_evidence
from content_data import validate_compatibility

class QualificationTests(unittest.TestCase):
    def setUp(self):
        self.root=Path(__file__).resolve().parents[1]
        self.source=self.root/'modules/fireplace/3'
        raw=(self.source/'manifest.json').read_bytes()
        self.manifest=json.loads(raw);self.digest=hashlib.sha256(raw).hexdigest()
    def report(self,target,free=70000):
        return dict(schema=1,measurement='sampled-micropython-gc',module='fireplace',package_version=3,module_sha256=self.digest,target=target,lcdata='0.6.2',firmware='1.29.0',scenario='match',duration_ms=180000,required_ms=180000,min_free_bytes=free,max_allocated_bytes=200000,baseline_free_bytes=100000,reserve_bytes=49152,samples=600,frames=500,http_requests=5,last_http_ms=180000,errors=0,memory_errors=0,network='ap',status='passed' if free>=49152 else 'failed')
    def test_pico_low_headroom_restricts_to_xiao(self):
        reports=[self.report('pico2w',30000),self.report('xiao_esp32c5')]
        self.assertEqual(decide(self.manifest,self.digest,reports),['xiao_esp32c5'])
    def test_missing_incomplete_stale_or_fabricated_pass_rejected(self):
        pico=self.report('pico2w');xiao=self.report('xiao_esp32c5')
        with self.assertRaises(ValueError):decide(self.manifest,self.digest,[xiao])
        for change in ({'duration_ms':1,'last_http_ms':0,'status':'incomplete'},{'module_sha256':'0'*64},{'min_free_bytes':1},{'http_requests':0,'status':'incomplete'},{'reserve_bytes':1}):
            with self.assertRaises(ValueError):decide(self.manifest,self.digest,[dict(pico,**change),xiao])
    def test_new_release_preserves_old_files_and_records_evidence(self):
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory);parent=root/'modules/fireplace/3';parent.mkdir(parents=True)
            for path in self.source.iterdir():(parent/path.name).write_bytes(path.read_bytes())
            original=(parent/'manifest.json').read_bytes()
            result=qualify(parent,4,[self.report('pico2w',30000),self.report('xiao_esp32c5')],root)
            self.assertEqual(json.loads((result/'manifest.json').read_text())['targets'],['xiao_esp32c5'])
            self.assertEqual((parent/'manifest.json').read_bytes(),original)
            self.assertEqual((result/'module.py').read_bytes(),(parent/'module.py').read_bytes())
            self.assertEqual(len(list((root/'benchmarks/fireplace/4').glob('*.json'))),2)
            self.assertEqual(validate_evidence(root),2)
            changed=json.loads((result/'manifest.json').read_text());changed['targets']=['pico2w','xiao_esp32c5']
            (result/'manifest.json').write_text(json.dumps(changed))
            with self.assertRaises(ValueError):validate_evidence(root)
    def test_discovery_metadata_is_bound_to_exact_catalog(self):
        item=dict(id='fireplace',version=3,sha256=self.digest)
        catalog=dict(schema=1,revision=4,category='modules',items=[item])
        details=dict(item,targets=['xiao_esp32c5'],min_lcdata='0.2.0',capabilities=[])
        metadata=dict(schema=1,revision=4,category='modules',items=[details])
        self.assertEqual(validate_compatibility(metadata,catalog),metadata)
        with self.assertRaises(ValueError):validate_compatibility(dict(metadata,revision=3),catalog)
        with self.assertRaises(ValueError):validate_compatibility(dict(metadata,items=[dict(details,sha256='0'*64)]),catalog)

    def test_extra_fields_cannot_publish_private_metadata(self):
        with self.assertRaises(ValueError):validate_report(dict(self.report('pico2w'),password='private'))

if __name__=='__main__':unittest.main()
