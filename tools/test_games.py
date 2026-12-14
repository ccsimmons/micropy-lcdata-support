"""Host-only demo timing, rendering, maze coverage and selection checks."""
from pathlib import Path
import unittest
import types

ROOT=Path(__file__).resolve().parents[1]

def load(path):
    namespace={};exec(path.read_text(),namespace);return namespace

class Display:
    def __init__(self):self.messages=[];self.rectangles=0
    def fill(self,c):pass
    def text(self,text,x,y,c):
        assert 0<=x and x+len(text)*8<=135 and 0<=y<=232,(text,x,y)
        self.messages.append(text)
    def fill_rect(self,x,y,w,h,c):
        assert 0<=x<x+w<=135 and 0<=y<y+h<=240,(x,y,w,h)
        assert all(type(v) is int for v in (x,y,w,h))
        self.rectangles+=1

class Library:
    @property
    def catalog(self):return [dict(id=g,name=g) for g in ('pacman','pitfall','tetris','pole_position')]
    def load(self,game):
        if game not in [g['id'] for g in self.catalog]:raise ValueError('Unknown game')
        version='2' if game in ('pacman','tetris') else '1'
        return load(ROOT/'downloadables/games'/game/version/'game.py')
    def create(self,game,seed):return self.load(game)['create'](seed)

class GamesTest(unittest.TestCase):
    def player(self,game):
        return load(ROOT/'modules/video_game/1/module.py')['create'](types.SimpleNamespace(library=Library()),{'game':game})
    def test_every_demo_and_exact_end_timing(self):
        for game in ('pacman','pitfall','tetris','pole_position'):
            with self.subTest(game=game):
                player=self.player(game);display=Display()
                for _ in range(1199):player.update(100,display)
                self.assertEqual(player.phase(),'demo')
                player.update(100,display)
                if game=='pole_position':
                    self.assertEqual(player.phase(),'wreck')
                    player.update(9999,display);self.assertEqual(player.phase(),'wreck')
                    player.update(1,display)
                self.assertEqual(player.phase(),'game_over')
                self.assertEqual(display.messages[-4:],['Game Over','Please deposit','a quarter','to continue'])
                player.update(10000,display);self.assertEqual(player.elapsed,0)
                self.assertEqual(player.phase(),'demo')
    def test_pacman_covers_and_changes_random_boards(self):
        game=Library().create('pacman',123);canvas=load(ROOT/'modules/video_game/1/module.py')['Canvas'](Display())
        game.update(0,canvas);first=set(game.cells)
        self.assertEqual(set(game.route),first)
        game.update(23999,canvas);self.assertFalse(game.pellets)
        game.update(24000,canvas);self.assertNotEqual(first,game.cells)
    def test_tetris_finishes_full_and_clears_lines(self):
        game=Library().create('tetris',123);canvas=load(ROOT/'modules/video_game/1/module.py')['Canvas'](Display())
        for t in range(0,120001,100):game.update(t,canvas)
        self.assertTrue(any(game.grid[0]))
        self.assertGreater(game.lines,0)
    def test_score_rendering_without_cpython_only_string_methods(self):
        class DeviceString(str):
            def zfill(self, width):
                raise AttributeError('MicroPython has no str.zfill')
        for name, expected in [('pacman','000010'),('tetris','LINES 000')]:
            namespace=Library().load(name)
            namespace['str']=DeviceString
            game=namespace['create'](123)
            display=Display()
            game.update(0,load(ROOT/'modules/video_game/1/module.py')['Canvas'](display))
            self.assertIn(expected,display.messages)

    def test_selection_validation_and_restart(self):
        player=self.player('pacman');player.update(2000,Display())
        with self.assertRaises(ValueError):player.configure({'game':'unknown'})
        self.assertEqual(player.game,'pacman');self.assertEqual(player.elapsed,2000)
        with self.assertRaises(ValueError):player.configure({'game':'tetris','play':True})
        self.assertEqual(player.configure({'game':'tetris'}),{'game':'tetris'})
        self.assertEqual(player.elapsed,0)
    def test_no_games_does_not_reseed_or_crash(self):
        library=types.SimpleNamespace(catalog=[])
        player=load(ROOT/'modules/video_game/1/module.py')['create'](types.SimpleNamespace(library=library),{})
        display=Display();player.update(120000,display)
        self.assertIn('Download games',display.messages)

if __name__=='__main__':unittest.main()
