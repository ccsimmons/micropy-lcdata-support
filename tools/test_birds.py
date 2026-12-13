"""Offline bird schema/photo/credit/layout and playback checks."""
from pathlib import Path
import ast,json,sys,types,unittest
from unittest.mock import patch
ROOT=Path(__file__).resolve().parents[1]
MODULE=ROOT/'modules/birds/2/module.py'

class Photo:
    def __init__(self,data,w,h,fmt):self.data,self.width,self.height=data,w,h
class Library:
    revision=0
    def __init__(self,ids):self.ids=list(ids);self.loaded=[]
    @property
    def catalog(self):return [dict(id=i,name=i) for i in self.ids]
    def load(self,item):self.loaded.append(item);return json.loads((ROOT/'downloadables/birds'/item/'1/bird.json').read_text())
    def resource(self,item,path):return (ROOT/'downloadables/birds'/item/'1'/path).read_bytes()
class Display:
    def __init__(self):self.texts=[];self.photos=[]
    def fill(self,color):pass
    def text(self,text,x,y,color):
        assert 0<=x and x+len(text)*8<=135 and 0<=y and y+8<=240,(text,x,y)
        self.texts.append((text,x,y))
    def blit(self,image,x,y):
        assert len(image.data)==12800 and (x,y)==(27,4)
        self.photos.append(image)

def namespace():
    with patch.dict(sys.modules,{'framebuf':types.SimpleNamespace(FrameBuffer=Photo,RGB565=1),'lib.st7789':types.SimpleNamespace(rgb=lambda r,g,b:((r&248)<<8)|((g&252)<<3)|(b>>3))}):
        values={};exec(MODULE.read_text(),values);return values

class BirdsTests(unittest.TestCase):
    def test_all_100_cards_photos_sources_and_layout_fit(self):
        ns=namespace();paths=sorted((ROOT/'downloadables/birds').glob('*/1/bird.json'));self.assertEqual(len(paths),100)
        ids=[]
        for path in paths:
            bird=path.parent.parent.name;ids.append(bird)
            with self.subTest(bird=bird):
                card=ns['validate_card'](json.loads(path.read_text()),bird)
                self.assertTrue(card['credits']['author']);self.assertTrue(card['credits']['license_url'].startswith('https://'))
                self.assertTrue(card['facts_source'].startswith('https://en.wikipedia.org/w/index.php?oldid='))
                lib=Library([bird]);mode=ns['create'](types.SimpleNamespace(library=lib),{})
                display=Display();mode.update(1,display)
                self.assertEqual(len(display.photos),1)
                body=[y for text,x,y in display.texts if y<231]
                self.assertLessEqual(max(body)+8,229)
                for label in ('Name:','Habitat:','Food:','Nesting:','Conservation:'):self.assertIn(label,[text for text,x,y in display.texts])
        self.assertEqual(len(set(ids)),100)
    def test_cycle_exact_duration_wrap_and_pause(self):
        ns=namespace();lib=Library(['northern_cardinal','blue_jay','american_robin']);mode=ns['create'](types.SimpleNamespace(library=lib),{'bird':'northern_cardinal','display':'cycle','duration':2});d=Display()
        mode.update(1999,d);self.assertEqual(mode.bird,'northern_cardinal')
        mode.update(1,d);self.assertEqual(mode.bird,'blue_jay')
        mode.update(4000,d);self.assertEqual(mode.bird,'northern_cardinal')
        mode.configure({'display':'single'});mode.update(20000,d);self.assertEqual(mode.bird,'northern_cardinal')
        self.assertEqual(mode.configure({'duration':5})['display'],'single')
    def test_empty_removal_and_new_install_refresh(self):
        ns=namespace();lib=Library([]);mode=ns['create'](types.SimpleNamespace(library=lib),{});d=Display();mode.update(100,d)
        self.assertIn('Download birds',[text for text,x,y in d.texts]);self.assertEqual(lib.loaded,[])
        lib.ids=['northern_cardinal'];lib.revision+=1;mode.update(0,d);self.assertEqual(mode.bird,'northern_cardinal')
        lib.ids=[];lib.revision+=1;mode.update(0,d);self.assertIsNone(mode.card);self.assertIsNone(mode.photo)
    def test_photo_and_data_credits_are_visible_on_card_and_page_metadata(self):
        ns=namespace();lib=Library(['northern_cardinal']);mode=ns['create'](types.SimpleNamespace(library=lib),{});d=Display()
        mode.update(0,d);self.assertTrue(any(text.startswith('Photo:') and y==231 for text,x,y in d.texts))
        mode.update(16000,d);self.assertIn(('Data: Wikipedia',3,231),d.texts)
        details=mode.snapshot()['details']
        self.assertTrue(details['credits']['author']);self.assertIn('Wikipedia',details['data_credit']);self.assertIn('IUCN',details['data_credit'])

    def test_invalid_settings_do_not_replace_selection(self):
        ns=namespace();lib=Library(['northern_cardinal']);mode=ns['create'](types.SimpleNamespace(library=lib),{})
        for values in ({'duration':0},{'duration':3601},{'duration':True},{'display':'invalid'},{'bird':'unknown'},{'extra':1}):
            with self.assertRaises(ValueError):mode.configure(values)
            self.assertEqual(mode.bird,'northern_cardinal')
        lib.resource=lambda *args:b'bad'
        with self.assertRaises(ValueError):mode.configure({'bird':'northern_cardinal'})
        self.assertEqual(mode.bird,'northern_cardinal')

if __name__=='__main__':unittest.main()
