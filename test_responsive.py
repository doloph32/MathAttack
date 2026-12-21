"""Exercise actual screen-to-canvas mapping with SDL's virtual display."""
import os
import tempfile
import unittest
from pathlib import Path

os.environ.setdefault("SDL_VIDEODRIVER","dummy")
os.environ.setdefault("SDL_AUDIODRIVER","dummy")
import pygame as pg
import main
import preferences
import responsive
import title_menu


class ResponsiveScreens(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        pg.init()
        main.ui.font.cache_clear()
        main.battle_art.font.cache_clear()
        main.phrase.cache_clear()

    @classmethod
    def tearDownClass(cls):
        pg.quit()

    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        folder = Path(temp.name)
        self.app = main.Application(folder/"adventure.json",folder/"settings.json")
        self.addCleanup(self.app.close)
        self.resize(390,844)

    def resize(self,w,h):
        self.app.screen = pg.display.set_mode((w,h),pg.RESIZABLE)
        self.app.frame(.01)

    def pixel(self,pos):
        w,h = self.app.canvas.get_size()
        view = preferences.viewport(self.app.screen,(w,h))
        return view.x+round(pos[0]*view.w/w),view.y+round(pos[1]*view.h/h)

    def finger(self,kind,pos,finger=1):
        x,y = self.pixel(pos)
        w,h = self.app.screen.get_size()
        self.app.event(pg.event.Event(kind,x=x/w,y=y/h,touch_id=0,finger_id=finger))

    def tap(self,action,finger=1):
        box = next(r for r,a in self.app.panel.buttons if a==action)
        self.finger(pg.FINGERDOWN,box.center,finger)
        self.finger(pg.FINGERUP,box.center,finger)
        self.app.frame(.02)

    def test_walk_interact_and_rotate(self):
        self.tap(title_menu.menu_rect(0).center)
        game = self.app.game
        pos = game.q.pos
        before = pos.copy()
        stick = self.app.stick.bounds
        self.finger(pg.FINGERDOWN,stick.center)
        self.finger(pg.FINGERMOTION,(stick.right-5,stick.centery))
        self.app.frame(.04)
        self.assertGreater(pos.x,before.x)
        self.assertEqual(pos.y,before.y)
        self.tap("Tab",2)
        self.assertEqual(game.q.focus,1)
        self.assertTrue(self.app.stick.direction)
        self.resize(844,390)
        self.assertFalse(self.app.panel.tall)
        self.assertFalse(self.app.stick.direction)
        self.assertIs(self.app.game,game)
        stick = self.app.stick.bounds
        self.finger(pg.FINGERDOWN,(stick.centerx,stick.top+4))
        self.assertLess(self.app.stick.direction.y,0)
        self.app.event(pg.event.Event(pg.WINDOWFOCUSLOST))
        self.assertFalse(self.app.stick.direction)
        pos.update(232,154)
        self.tap("E")
        self.assertEqual(game.q.travel.place,"Oak Smithy")
        game.q.travel.pos.update(240,160)
        self.tap("E")
        self.tap(("item",1))
        self.tap("Enter")
        self.assertIn("Chain vest",game.q.travel.bag)

    def test_touch_menus_remap_and_drag(self):
        self.tap(title_menu.menu_rect(2).center)
        slider = next(r for r,a in self.app.panel.buttons if callable(a))
        self.finger(pg.FINGERDOWN,slider.center)
        self.finger(pg.FINGERMOTION,(slider.left-5,slider.centery))
        self.finger(pg.FINGERUP,slider.center)
        self.assertEqual(self.app.prefs.values["master"],0)
        self.assertFalse(self.app.title.drag)
        self.tap(title_menu.tab_rect(3).center)
        self.tap(title_menu.row_rect(3,4).center)
        self.tap(pg.K_f)
        self.assertEqual(self.app.prefs.keys["E"],"F")
        self.tap(title_menu.BACK.center)
        self.tap(title_menu.menu_rect(0).center)
        self.app.game.q.pos.update(232,154)
        self.tap("F")
        self.assertEqual(self.app.game.q.travel.place,"Oak Smithy")

    def test_switch_to_touch_without_duplicate_mouse_input(self):
        self.resize(960,540)
        self.assertIsNone(self.app.panel)
        self.finger(pg.FINGERDOWN,title_menu.menu_rect(0).center)
        self.app.frame(.02)
        self.assertIsNotNone(self.app.panel)
        self.tap("M")
        box = next(r for r,a in self.app.panel.buttons if a=="1")
        self.tap("1")
        self.app.event(pg.event.Event(pg.MOUSEBUTTONDOWN,pos=self.pixel(box.center),touch=True,button=1))
        self.assertEqual(self.app.game.q.patrol.answer,"1")
        self.resize(360,800)
        self.tap("9")
        self.tap("Enter")
        self.assertEqual(self.app.game.q.patrol.solved,1)
        self.tap("Esc")
        self.tap("J")
        self.tap(("focus",2))
        self.assertEqual(self.app.game.q.focus,2)
        self.tap("F1")
        self.tap(("realm",8))
        self.assertEqual(self.app.game.atlas,8)
        self.tap("Esc")
        self.tap("Esc")
        self.assertIsNone(self.app.game)
        self.tap(title_menu.menu_rect(0).center)
        self.assertEqual(self.app.title.page,"confirm")
        self.tap(title_menu.CANCEL.center)
        self.assertEqual(self.app.title.page,"home")

    def test_layout_bounds_and_mouse_mapping(self):
        self.resize(600,600)
        r = next(r for r,a in self.app.panel.buttons if a==title_menu.menu_rect(0).center)
        self.app.event(pg.event.Event(pg.MOUSEBUTTONDOWN,pos=self.pixel(r.center),button=1))
        for size in ((320,568),(360,900),(720,720),(800,600),(812,375),(720,300)):
            with self.subTest(size=size):
                self.resize(*size)
                app = self.app
                self.assertEqual(app.canvas.get_size(),responsive.canvas_size(size))
                boxes = [r for r,a in app.game.buttons]+[app.stick.bounds]
                for i,rect in enumerate(boxes):
                    self.assertTrue(app.canvas.get_rect().contains(rect))
                    self.assertEqual(rect.collidelist(boxes[:i]),-1)
                    pos = preferences.canvas_point(app.screen,self.pixel(rect.center),app.canvas.get_size())
                    self.assertTrue(rect.collidepoint(pos))
        self.resize(1200,675)
        self.assertIsNone(self.app.panel)

    def test_battle_and_lock_keypads(self):
        self.tap(title_menu.menu_rect(0).center)
        q = self.app.game.q
        q.pos.update(main.FOES[0][0])
        self.tap("E")
        self.tap("2")
        self.resize(844,390)
        for digit in str(q.patrol.result):
            self.tap(digit)
        self.tap("Enter")
        self.assertEqual(q.patrol.turn,2)
        self.tap("1")
        self.assertIn(0,q.patrol.defeated)
        for group in main.GROUPS:
            q.items.update(group)
        q.done.update(range(4))
        self.tap("F1")
        self.tap(("realm",2))
        self.assertEqual(q.patrol.level,2)
        self.tap("J")
        self.resize(375,812)
        self.tap("J")
        q.patrol.defeated.add(0)
        q.frost.pos.update(main.ui.BEACONS[0])
        self.tap("E")
        self.assertEqual(q.frost.lock,0)
        for digit in str(main.ui.LOCKS[0][2]):
            self.tap(digit)
        self.tap("Enter")
        self.assertIn(0,q.frost.lit)


if __name__=="__main__":
    unittest.main()
