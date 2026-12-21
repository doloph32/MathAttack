"""Headless integration checks. Uses temporary files, never the player's save."""
import os
import tempfile
import unittest
from pathlib import Path

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
import pygame as pg
import checkpoint
import frostfall as frost
import main


class Chapters(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        pg.init()
        cls.screen = pg.Surface((1200,675))

    @classmethod
    def tearDownClass(cls):
        pg.quit()

    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.path = Path(temp.name)/"test.json"
        self.game = main.Game(self.path)

    def show(self):
        self.game.draw(self.screen,False)

    def press(self,key):
        self.game.key(pg.event.Event(pg.KEYDOWN,key=key,unicode=chr(key) if 32<=key<=126 else ""))

    def type_number(self,num):
        for ch in str(num):
            self.press(ord(ch))
        self.press(pg.K_RETURN)

    def walk(self,destination):
        # Drive the same collision and pickup code as real keyboard input.
        q = self.game.q
        pos = q.frost.pos if q.patrol.second else q.travel.pos if q.travel.place else q.pos
        for _ in range(1200):
            delta = pg.Vector2(destination)-pos
            if delta.length() < 3:
                self.show()
                return
            d = pg.Vector2(*(0 if abs(v)<2 else (1 if v>0 else -1) for v in delta))
            self.game.update(d,1/60)
        self.fail(f"Could not walk from {pos} to {destination}")

    def coronation(self):
        self.press(pg.K_l)
        self.assertFalse(self.game.q.patrol.second)
        for i,group in enumerate(main.GROUPS):
            for point in group:
                self.walk(point)
                if i==3:
                    self.press(pg.K_e)
            self.walk(main.PEOPLE[i][1])
            self.press(pg.K_e)
            self.assertIn(i,self.game.q.done)
            self.assertEqual(self.game.q.travel.coins,30+15*(i+1))
        self.assertEqual(self.game.ending,1)
        self.show()
        self.press(pg.K_l)
        self.assertTrue(self.game.q.patrol.second)
        self.show()

    def battle(self,i):
        p = self.game.q.patrol
        self.walk(frost.FOES[i][0])
        self.press(pg.K_e)
        self.assertEqual(p.enemy,i)
        self.show()
        for _ in range(25):
            if p.enemy is None:
                break
            if p.enraged:
                self.show()
            key = pg.K_3 if p.heavy else pg.K_4 if p.hp<=18 and p.potions else pg.K_1
            self.press(key)
        self.assertIn(i,p.defeated)

    def light(self,i):
        f = self.game.q.frost
        self.walk(frost.BEACONS[i])
        self.press(pg.K_e)
        self.assertEqual(f.lock,i)
        self.type_number(0)
        self.assertTrue(f.hint)
        self.show()
        self.type_number((20,22,9)[i])
        self.assertIn(i,f.lit)
        self.show()
        self.press(pg.K_e)
        self.assertIsNone(f.lock)

    def test_whole_journey(self):
        self.show()
        self.coronation()
        self.walk(frost.GUIDE)
        self.press(pg.K_e)
        self.assertTrue(self.game.q.frost.met)
        self.walk(frost.BEACONS[0])
        self.press(pg.K_e)
        self.assertIsNone(self.game.q.frost.lock)
        self.battle(0)
        self.light(0)
        self.walk((450,265))
        self.walk((530,265))
        self.walk((635,265))
        self.walk((1134,360))
        for _ in range(60):
            self.game.update(pg.Vector2(1,0),1/60)
        self.assertLess(self.game.q.frost.pos.x,1150)
        self.battle(2)
        self.light(2)
        self.press(pg.K_j)
        self.show()
        self.press(pg.K_j)
        self.press(pg.K_l)
        self.assertEqual(self.game.q.patrol.defeated,set())
        self.press(pg.K_l)
        self.game = main.Game(self.path)
        self.assertEqual(self.game.q.frost.lit,{0,2})
        self.assertEqual(self.game.q.patrol.defeated,{0,2})
        self.assertTrue(self.game.q.frost.met)
        self.show()
        self.battle(1)
        self.light(1)
        self.walk((1122,360))
        self.walk((1180,360))
        self.walk((1260,360))
        self.battle(3)
        self.assertEqual(self.game.ending,2)
        self.assertEqual(self.game.q.travel.coins,200)
        self.show()
        self.press(pg.K_RETURN)
        self.game = main.Game(self.path)
        self.assertIsNone(self.game.q.frost.objective(self.game.q))
        self.show()
        self.press(pg.K_l)
        self.assertFalse(self.game.q.patrol.second)
        self.assertEqual(len(self.game.q.done),4)

    def test_bridges_chests_shops_and_restore(self):
        self.coronation()
        self.walk(frost.CHESTS[0])
        self.press(pg.K_e)
        self.press(pg.K_e)
        self.assertEqual(self.game.q.travel.coins,106)
        self.walk((452,371))
        for _ in range(30):
            self.game.update(pg.Vector2(1,0),1/60)
        self.assertLess(self.game.q.frost.pos.x,470)
        self.walk((450,505))
        self.walk((530,505))
        self.walk((632,505))
        self.walk(frost.CHESTS[1])
        self.press(pg.K_e)
        self.press(pg.K_l)
        self.walk((232,154))
        self.press(pg.K_e)
        self.walk((240,161))
        self.press(pg.K_e)
        self.press(pg.K_RETURN)
        self.press(pg.K_ESCAPE)
        self.press(pg.K_l)
        self.press(pg.K_F5)
        self.press(pg.K_F9)
        self.show()
        self.press(pg.K_RETURN)
        q = self.game.q
        self.assertEqual(q.travel.bag,{"Steel sword":1,"Red potion":1})
        self.assertEqual(q.travel.coins,71)
        self.assertEqual(q.frost.treasures,{0,1})
        self.press(pg.K_i)
        self.show()
        self.press(pg.K_ESCAPE)
        self.press(pg.K_l)
        self.assertEqual(q.travel.place,"Oak Smithy")
        self.show()
        self.press(pg.K_j)
        self.press(pg.K_r)
        self.press(pg.K_ESCAPE)
        self.assertEqual(len(q.done),4)
        self.press(pg.K_j)
        self.press(pg.K_r)
        self.press(pg.K_RETURN)
        self.assertEqual(self.game.q.done,set())
        self.assertEqual(main.Game(self.path).q.done,set())

    def test_ignored_keys_and_answer_editing(self):
        q = self.game.q
        p = q.patrol
        for second in (False, True):
            p.second = second
            p.start(0, q)
            def state():
                return (p.turn, p.hp, p.foe, p.potions, p.enemy, p.page, p.note, p.answer)
            for key in (pg.K_x, pg.K_SPACE, pg.K_LEFT, pg.K_BACKSPACE, pg.K_RETURN, pg.K_4):
                before = state()
                self.press(key)
                self.assertEqual(state(), before)
            self.press(pg.K_2)
            before = state()
            self.press(pg.K_7)
            self.press(pg.K_BACKSPACE)
            self.press(pg.K_BACKSPACE)
            self.press(pg.K_RETURN)
            self.press(pg.K_a)
            self.game.key(pg.event.Event(pg.KEYDOWN, key=pg.K_LSHIFT))
            self.assertEqual(state(), before)
            self.type_number(p.result)
            self.assertEqual(p.foe, before[2] - p.rune)
            self.assertEqual(p.turn, 2)
            self.press(pg.K_ESCAPE)
        self.assertTrue(self.game.running)

    def test_village_maths_backspace_before_first_battle(self):
        p = self.game.q.patrol
        self.press(pg.K_m)
        self.press(pg.K_BACKSPACE)
        self.press(pg.K_1)
        self.press(pg.K_8)
        self.press(pg.K_BACKSPACE)
        self.press(pg.K_z)
        self.assertEqual(p.answer, "1")
        self.assertEqual(p.solved, 0)
        self.press(pg.K_9)
        self.press(pg.K_KP_ENTER)
        self.assertEqual(p.solved, 1)
        self.assertTrue(self.game.running)

    def test_damaged_save(self):
        self.path.write_text("not a checkpoint",encoding="utf-8")
        self.game = main.Game(self.path)
        self.game.save()
        self.assertEqual(self.path.read_text(encoding="utf-8"),"not a checkpoint")
        self.press(pg.K_F5)
        _,err = checkpoint.load(main.Adventure,self.path)
        self.assertIsNone(err)


if __name__=="__main__":
    unittest.main()


