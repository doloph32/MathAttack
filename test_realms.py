"""Play from a legacy Frostfall save to the final credits, without player files."""
import json
import os
from pathlib import Path
import tempfile
import unittest

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

import pygame as pg
import checkpoint
import main
import realms


# Keep this independent of the current save writer so incompatible changes surface.
LEGACY = {
    "version": 1,
    "village": {
        "position": [952, 202], "cat": [703, 175], "focus": 0,
        "items": [[65, 213], [406, 160], [775, 215], [128, 158], [594, 222],
                  [1040, 159], [355, 163], [315, 224], [621, 158], [1092, 212]],
        "done": [0, 1, 2, 3],
    },
    "travel": {"place": None, "position": [0, 0], "collected": [],
               "coins": 200, "bag": {}, "fed": False},
    "patrol": {"second": True, "solved": 0, "victories": [[], [0, 1, 2, 3]]},
    "frostfall": {"position": [1395, 355], "lit": [0, 1, 2], "treasures": [],
                  "met": True, "visited": True},
}

# Heat instructions use R for the right valve and L for the left.
ANSWERS = {
    3: ("24", "33", "12"),
    4: ("1321", "24132", "314224"),
    5: ("19", "80", "36"),
    6: ("RRRL", "RRRL", "RRRRLLLL"),
    7: ("2", "8", "2"),
    8: ("4132124", "RRRL", "12"),
}


class Realms(unittest.TestCase):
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
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.path = Path(folder.name) / "legacy.json"
        self.path.write_text(json.dumps(LEGACY), encoding="utf-8")
        self.game = main.Game(self.path)
        self.assertIsNone(self.game.error)

    def press(self, *keys):
        for key in keys:
            char = chr(key) if 32 <= key < 127 else ""
            self.game.key(pg.event.Event(pg.KEYDOWN, key=key, unicode=char))

    def walk(self, dest):
        region = self.game.q.region
        path = region.path(dest)
        self.assertTrue(path or region.pos.distance_to(dest) < 4, (region.level, region.pos, dest))
        for point in path:
            for _ in range(45):
                delta = pg.Vector2(point) - region.pos
                if delta.length() < 3:
                    break
                direction = pg.Vector2(*(0 if abs(x) < 2 else 1 if x > 0 else -1 for x in delta))
                self.game.update(direction, .025)
            else:
                self.fail(f"Level {region.level} cannot walk from {region.pos} to {point}")

    def battle(self, index):
        q = self.game.q
        p = q.patrol
        self.walk(q.region.foes[index][0])
        self.press(pg.K_e)
        self.assertEqual(p.enemy, index)
        before = q.travel.coins
        for _ in range(50):
            if p.enemy is None:
                break
            if p.heavy:
                self.press(pg.K_3)
            elif p.hp <= p.incoming + 8 and p.potions:
                self.press(pg.K_4)
            else:
                self.press(pg.K_1)
        self.assertIn(index, p.defeated, (p.level, p.roster[index][1], p.hp, p.foe))
        self.assertEqual(q.travel.coins, before + 20)

    def seal(self, i):
        q = self.game.q
        r = q.region
        self.walk(r.sites[i])
        self.press(pg.K_e)
        self.assertEqual(r.lock, i)
        before = q.travel.coins
        self.press(pg.K_1, pg.K_RETURN)
        self.assertTrue(r.hint)
        self.assertEqual(r.lock, i)
        self.assertEqual(q.travel.coins, before)
        if r.mode == "echo":
            self.press(pg.K_SPACE)
            self.assertEqual(r.entry, "")
        for symbol in ANSWERS[r.level][i]:
            self.press({"R": pg.K_RIGHT, "L": pg.K_LEFT}.get(symbol, ord(symbol)))
        self.press(pg.K_RETURN)
        self.assertIsNone(r.lock)
        self.assertIn(i, r.lit)
        self.press(pg.K_e)
        self.assertIsNone(r.lock)
        self.assertEqual(q.travel.coins, before + 15)

    def test_migration_and_locked_atlas(self):
        q = self.game.q
        self.assertEqual(q.patrol.level, 2)
        self.assertEqual(q.frost.lit, {0, 1, 2})
        self.assertEqual(realms.unlocked(q), 3)
        self.assertEqual(q.patrol.victories, [set(), set(range(4))] + [set() for _ in range(6)])
        self.press(pg.K_F1, pg.K_RIGHT, pg.K_RIGHT, pg.K_RETURN)
        self.assertEqual(self.game.atlas, 4)
        self.assertEqual(q.patrol.level, 2)
        self.press(pg.K_LEFT, pg.K_RETURN)
        self.assertEqual(q.patrol.level, 3)
        data = json.loads(self.path.read_text(encoding="utf-8"))
        self.assertEqual(data["version"], 2)
        self.assertEqual(len(data["regions"]), 6)
        self.assertEqual(data["patrol"]["level"], 3)
        self.assertEqual(data["travel"], LEGACY["travel"])
        self.assertEqual(data["frostfall"], LEGACY["frostfall"])
        self.assertEqual(main.Game(self.path).q.patrol.level, 3)
        data["patrol"]["level"] = 8
        self.path.write_text(json.dumps(data), encoding="utf-8")
        self.assertIsNone(checkpoint.load(main.Adventure, self.path)[0])

    def test_six_realms(self):
        self.press(pg.K_F1, pg.K_RIGHT, pg.K_RETURN)
        for level in range(3, 9):
            q = self.game.q
            r = q.region
            self.assertEqual(q.patrol.level, level)
            self.assertEqual(realms.unlocked(q), level)
            self.walk(r.npc)
            self.press(pg.K_e)
            self.assertTrue(r.met)
            self.walk(r.sites[0])
            self.press(pg.K_e)
            self.assertIsNone(r.lock)
            for i in range(3):
                self.assertFalse(r.path(r.foes[3][0]))
                self.assertFalse(r.walkable(realms.tile(r.gate)))
                self.battle(i)
                self.seal(i)
            self.assertTrue(r.walkable(realms.tile(r.gate)))
            for i, point in enumerate(r.chests):
                self.walk(point)
                coins = q.travel.coins
                item = ("Red potion", "Honey loaf", "Red potion")[i]
                count = q.travel.bag.get(item, 0)
                self.press(pg.K_e, pg.K_e)
                self.assertEqual(q.travel.coins, coins + 10)
                self.assertEqual(q.travel.bag[item], count + 1)
            self.game = main.Game(self.path)
            loaded = self.game.q
            self.assertIsNone(self.game.error)
            self.assertEqual(loaded.region.pos, r.pos)
            self.assertEqual(loaded.region.lit, {0, 1, 2})
            self.assertTrue(loaded.region.met)
            self.assertEqual(loaded.region.treasures, set(range(len(r.chests))))
            self.assertEqual(loaded.travel.bag, q.travel.bag)
            self.assertEqual(loaded.patrol.roster, r.foes)
            self.battle(3)
            self.assertEqual(self.game.ending, level)
            self.assertIsNone(loaded.region.objective(loaded))
            self.assertEqual(realms.unlocked(loaded), min(level + 1, 8))
            self.press(pg.K_l)
        q = main.Game(self.path).q
        self.assertEqual(q.patrol.level, 1)
        self.assertEqual(q.travel.coins, 200 + 6 * (4 * 20 + 3 * 15 + 3 * 10))
        for level in range(2, 9):
            self.assertTrue(realms.cleared(q, level))

    def test_tracked_target_and_return_home(self):
        self.press(pg.K_F1,pg.K_RIGHT,pg.K_RETURN)
        self.game.q.region.tracked = 2
        self.press(pg.K_F5)
        self.game = main.Game(self.path)
        self.assertEqual(self.game.q.region.tracked,2)
        self.press(pg.K_l)
        title = main.Title(self.game.prefs)
        title.refresh(True,main.Game(self.path).q)
        self.assertEqual(title.level,1)
        self.assertEqual(title.available,3)

    def test_realm_screens(self):
        canvas = pg.Surface((1200, 675))
        self.press(pg.K_F1, pg.K_RIGHT)
        self.game.draw(canvas, False)
        self.press(pg.K_RETURN)
        self.game.draw(canvas, True)
        self.press(pg.K_j)
        self.game.draw(canvas, False)
        self.press(pg.K_j)
        self.battle(0)
        self.walk(self.game.q.region.sites[0])
        self.press(pg.K_e)
        self.game.draw(canvas, False)


if __name__ == "__main__":
    unittest.main()

