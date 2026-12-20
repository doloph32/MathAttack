"""Exercise the application shell using isolated saves and a virtual display."""
import os
import tempfile
import unittest
from collections import defaultdict
from pathlib import Path

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
import pygame as pg
import main
import preferences
from title_menu import BACK, menu_rect, row_rect, tab_rect


class TitleScreens(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        pg.init()
        # Another headless suite may have closed SDL before these tests.
        main.ui.font.cache_clear()
        main.battle_art.font.cache_clear()
        main.phrase.cache_clear()

    @classmethod
    def tearDownClass(cls):
        pg.quit()

    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.save = Path(temp.name) / "adventure.json"
        self.settings = Path(temp.name) / "settings.json"
        self.app = main.Application(self.save, self.settings)
        self.app.frame(.02)

    def tearDown(self):
        self.app.close()

    def press(self,*keys):
        for k in keys:
            self.app.event(pg.event.Event(pg.KEYDOWN,key=k,unicode=chr(k) if 32<=k<127 else ""))
        self.app.frame(.02)

    def click(self,rect):
        viewport = preferences.viewport(self.app.screen)
        x = viewport.x+round(rect.centerx*viewport.w/1200)
        y = viewport.y+round(rect.centery*viewport.h/675)
        for kind in (pg.MOUSEBUTTONDOWN,pg.MOUSEBUTTONUP):
            self.app.event(pg.event.Event(kind,pos=(x,y),button=1))
        self.app.frame(.02)

    def test_no_save_and_replacement_confirmation(self):
        self.assertIsNone(self.app.game)
        self.click(menu_rect(1))
        self.assertIsNone(self.app.game)
        self.assertFalse(self.save.exists())
        self.press(pg.K_RETURN)
        self.app.game.q.travel.coins = 121
        self.press(pg.K_ESCAPE)
        self.assertIsNone(self.app.game)
        old = self.save.read_bytes()
        self.click(menu_rect(0))
        self.assertEqual(self.app.title.page,"confirm")
        self.press(pg.K_RETURN)
        self.assertIsNone(self.app.game)
        self.assertEqual(self.save.read_bytes(),old)
        self.click(menu_rect(1))
        self.assertEqual(self.app.game.q.travel.coins,121)
        self.press(pg.K_ESCAPE,pg.K_UP,pg.K_RETURN,pg.K_RIGHT,pg.K_RETURN)
        self.assertEqual(self.app.game.q.travel.coins,30)
        self.assertFalse(self.app.game.q.done)

    def test_continue_second_level(self):
        self.press(pg.K_RETURN)
        q = self.app.game.q
        for group in main.GROUPS:
            q.items.update(group)
        q.done.update(range(4))
        self.press(pg.K_l)
        self.assertTrue(q.patrol.second)
        self.press(pg.K_ESCAPE)
        self.assertIn("Frostfall",self.app.title.preview)
        self.assertEqual(self.app.title.selected,1)
        self.press(pg.K_RETURN)
        self.assertTrue(self.app.game.q.patrol.second)
        self.assertEqual(self.app.game.q.done,set(range(4)))

    def test_damaged_checkpoint_is_preserved(self):
        self.save.write_bytes(b"invalid")
        self.app.refresh()
        self.assertFalse(self.app.title.can_resume)
        self.click(menu_rect(0))
        self.press(pg.K_ESCAPE)
        self.click(menu_rect(1))
        self.app.close()
        self.assertEqual(self.save.read_bytes(),b"invalid")
        self.assertIsNone(self.app.game)

    def test_options_persist_and_keys_actually_change(self):
        self.click(menu_rect(2))
        self.press(pg.K_LEFT)
        self.assertEqual(self.app.prefs.values["master"],75)
        self.click(tab_rect(1))
        self.press(pg.K_RIGHT,pg.K_DOWN,pg.K_LEFT)
        self.click(tab_rect(2))
        self.press(pg.K_DOWN,pg.K_DOWN,pg.K_RIGHT)
        self.click(tab_rect(3))
        self.click(row_rect(3,4))
        self.press(pg.K_r)
        self.assertTrue(self.app.title.capture)
        self.press(pg.K_f)
        self.click(row_rect(3,0))
        self.press(pg.K_s)
        self.click(BACK)
        self.assertFalse(self.save.exists())
        self.app.close()
        self.app = main.Application(self.save,self.settings)
        prefs = self.app.prefs
        self.assertEqual(prefs.values["master"],75)
        self.assertEqual(prefs.values["filter"],"Smooth")
        self.assertEqual(prefs.values["particles"],"Reduced")
        self.assertEqual(prefs.values["fps"],90)
        self.assertEqual(prefs.keys["E"],"F")
        self.assertEqual(prefs.keys["S"],"W")
        held = defaultdict(int,{pg.K_s:1})
        self.assertEqual(prefs.movement(held),pg.Vector2(0,-1))
        self.press(pg.K_RETURN)
        game = self.app.game
        game.q.pos.update(232,154)
        self.press(pg.K_e)
        self.assertIsNone(game.q.travel.place)
        self.press(pg.K_f)
        self.assertEqual(game.q.travel.place,"Oak Smithy")
        self.press(pg.K_ESCAPE)
        self.click(menu_rect(2))
        self.click(tab_rect(3))
        self.click(row_rect(3,9))
        self.assertEqual(self.app.prefs.keys,preferences.DEFAULT_KEYS)

    def click_action(self,action):
        rect = next(r for r,a in self.app.game.buttons if a==action)
        self.click(rect)

    def test_mouse_on_field_and_shop(self):
        self.press(pg.K_RETURN)
        q = self.app.game.q
        self.click_action("J")
        self.click_action(("focus",1))
        self.assertEqual(q.focus,1)
        self.click_action("J")
        self.click_action("F1")
        self.click_action(("realm",8))
        self.assertEqual(self.app.game.atlas,8)
        self.click_action("Esc")
        q.pos.update(232,154)
        self.app.frame(.02)
        self.click_action("E")
        q.travel.pos.update(240,160)
        self.app.frame(.02)
        self.click_action("E")
        self.click_action(("item",1))
        self.click_action("Enter")
        self.assertIn("Chain vest",q.travel.bag)
        self.click_action("Esc")
        self.click_action("I")
        self.click_action(("item",0))
        self.click_action("Esc")
        self.click_action("Esc")
        self.assertIsNone(self.app.game)

    def test_mouse_battle_and_puzzles(self):
        self.press(pg.K_RETURN)
        q = self.app.game.q
        self.click_action("M")
        for key in ("1","9","Enter","Esc"):
            self.click_action(key)
        self.assertEqual(q.patrol.solved,1)
        q.pos.update(main.FOES[0][0])
        self.app.frame(.02)
        self.click_action("E")
        self.click_action("2")
        for key in str(q.patrol.result):
            self.click_action(key)
        self.click_action("Enter")
        self.assertEqual(q.patrol.turn,2)
        self.click_action("1")
        self.assertIn(0,q.patrol.defeated)
        for group in main.GROUPS:
            q.items.update(group)
        q.done.update(range(4))
        q.frost.lit.update(range(3))
        for level in range(2,6):
            q.patrol.victories[level-1].update(range(4))
            if level>2:
                q.realms[level].lit.update(range(3))
        self.click_action("F1")
        self.click_action(("realm",6))
        self.assertEqual(q.patrol.level,6)
        q.patrol.defeated.add(0)
        q.region.pos.update(q.region.sites[0])
        self.app.frame(.02)
        self.click_action("E")
        for key in ("Right","Right","Right","Left","Enter"):
            self.click_action(key)
        self.assertIn(0,q.region.lit)

    def test_video_and_volume(self):
        self.press(pg.K_DOWN,pg.K_RETURN)
        self.assertEqual(self.app.title.page,"options")
        self.click(pg.Rect(555,225,4,4))
        self.assertEqual(self.app.prefs.volume("music"),0)
        self.assertEqual(self.app.prefs.volume("effects"),0)
        self.press(pg.K_TAB,pg.K_TAB,pg.K_RIGHT)
        self.assertTrue(self.app.prefs.values["fullscreen"])
        self.press(pg.K_LEFT)
        self.assertFalse(self.app.prefs.values["fullscreen"])
        self.press(pg.K_DOWN,pg.K_RIGHT)
        self.assertEqual(self.app.screen.get_width(),self.app.prefs.values["width"])
        self.click(BACK)
        self.click(menu_rect(3))
        self.assertFalse(self.app.running)
        self.assertFalse(self.save.exists())


if __name__=="__main__":
    unittest.main()

