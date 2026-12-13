"""City data bounds, animation changes and selection behavior."""
import importlib.util,json,sys,types,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.modules.setdefault('lib',types.ModuleType('lib'))
sys.modules.setdefault('lib.st7789',types.SimpleNamespace(rgb=lambda r,g,b:(r<<16)|(g<<8)|b))
spec=importlib.util.spec_from_file_location('skylines',ROOT/'modules/city_skylines/1/module.py');scene=importlib.util.module_from_spec(spec);spec.loader.exec_module(scene)
class Canvas:
 def __init__(self):self.ops=[]
 def __getattr__(self,name):return lambda *args:self.ops.append((name,args))
class SkylinesTests(unittest.TestCase):
 def setUp(self):
  paths=list((ROOT/'modules/city_skylines/1').glob('*.json'))+list((ROOT/'downloadables/cities').glob('*/*/city.json'))
  self.cards={d['id']:d for p in paths if p.name!='manifest.json' for d in [json.loads(p.read_text())]}
  self.library=types.SimpleNamespace(revision=0,catalog=[dict(id=id) for id in self.cards],load=lambda id:self.cards[id])
 def test_all_six_cities_and_bounded_animated_rendering(self):
  self.assertEqual(set(self.cards),{'atlanta','chicago','nyc','la','paris','london'})
  mode=scene.create(types.SimpleNamespace(library=self.library),{})
  for id,card in self.cards.items():
   scene.validate_city(card,id);mode.configure({'city':id})
   a,b=Canvas(),Canvas();mode.update(0,a);mode.update(1200,b)
   self.assertNotEqual(a.ops,b.ops);self.assertLess(len(a.ops),600)
   self.assertIn(('text',(card['name'].upper(),(135-len(card['name'])*8)//2,217,scene.LIGHT)),b.ops)
 def test_settings_and_invalid_content(self):
  mode=scene.create(types.SimpleNamespace(library=self.library),{'city':'paris'});self.assertEqual(mode.city,'paris')
  for values in ({'city':'missing'},{'city':42},{'duration':1}):
   with self.assertRaises(ValueError):mode.configure(values)
  bad=dict(self.cards['paris'],buildings=[[134,30,100]])
  with self.assertRaises(ValueError):scene.validate_city(bad,'paris')
 def test_removed_selected_city_falls_back_to_default(self):
  mode=scene.create(types.SimpleNamespace(library=self.library),{'city':'la'})
  self.library.catalog=[dict(id='atlanta')];self.library.revision+=1
  mode.update(10,Canvas());self.assertEqual(mode.city,'atlanta')
if __name__=='__main__':unittest.main()
