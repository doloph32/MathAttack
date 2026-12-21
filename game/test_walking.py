"""Exercise Pip's gait through the real movement and collision code."""
import os
import unittest
from unittest.mock import Mock

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
import pygame as pg
import main
import walking


class Walking(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        pg.init()
        main.phrase.cache_clear()

    @classmethod
    def tearDownClass(cls):
        pg.quit()

    def setUp(self):
        self.game = main.Game(adventure=main.Adventure())

    def test_village_stride_at_different_frame_rates_and_speeds(self):
        game = self.game
        self.assertEqual(game.walk.facing, (0, 1))
        distance = 0
        for fps, direction in ((30, (1, 0)), (60, (-1, 0))):
            for _ in range(3 * fps // 10):
                game.update(pg.Vector2(direction), 1 / fps)
            distance += 96 * .3
            self.assertAlmostEqual(game.walk.distance, distance % walking.STRIDE)
            self.assertEqual(game.walk.facing, direction)
        game.q.travel.bag["Trail boots"] = 1
        game.update(pg.Vector2(0, -1), .05)
        distance += 96 * 1.3 * .05
        self.assertAlmostEqual(game.walk.distance, distance % walking.STRIDE)
        self.assertEqual(game.walk.facing, (0, -1))

    def test_entering_a_shop_only_counts_steps_inside(self):
        game = self.game
        game.q.pos.update(232, 154)
        game.q.travel.interact(game.q)
        self.assertEqual(game.q.travel.place, "Oak Smithy")
        game.update(pg.Vector2(0, 1), .05)
        self.assertAlmostEqual(game.walk.distance, 110 * .05)
        self.assertEqual(game.walk.facing, (0, 1))

    def test_bank_blocks_a_step_and_allows_sliding(self):
        game = self.game
        game.q.patrol.level = 2
        pos = game.q.frost.pos
        pos.update(469, 371)
        game.update(pg.Vector2(1, 0), .05)
        self.assertEqual(game.walk.distance, 0)
        self.assertEqual(game.walk.strength, 0)
        game.update(pg.Vector2(1, 1), .05)
        self.assertEqual(pos.x, 469)
        self.assertGreater(pos.y, 371)
        self.assertAlmostEqual(game.walk.distance, pos.y - 371)
        self.assertEqual(game.walk.facing, (0, 1))

    def test_snow_and_sound_follow_alternating_steps(self):
        game = self.game
        game.q.patrol.level = 2
        game.chimes.step = Mock()
        for _ in range(24):
            game.update(pg.Vector2(1,0),1/60)
        self.assertEqual([call.args[0] for call in game.chimes.step.call_args_list],[1,-1])
        first,second = game.q.frost.trail
        self.assertGreater(second.x,first.x)
        self.assertGreater(first.y,second.y)
        for _ in range(10):
            game.update(pg.Vector2(),1/60)
        self.assertEqual(game.chimes.step.call_count,2)
        self.assertEqual(len(game.q.frost.trail),2)

    def test_supporting_boot_stays_planted_and_free_boot_lifts(self):
        walk = walking.WalkCycle()
        walk.advance(pg.Vector2(12,0),.125)
        # Through a half-stride the nearest sole remains at one world x.
        for distance in range(0,24,2):
            actor = walk.pose()
            self.assertIs(actor,walk.pose())
            def sole(y):
                return [x+distance for x in range(actor.image.get_width())
                        if actor.image.get_at((x,y)).a]
            if distance==0:
                planted = sole(50)
                self.assertTrue(planted)
                # Two separate boots touch at heel strike.
                self.assertEqual(len(sole(49)),2*len(planted)+1)
            self.assertEqual(sole(50),planted)
            if distance==12:
                # The upper edge of the sole includes the raised heel.
                self.assertEqual(len(sole(49)),len(planted)+1)
            walk.advance(pg.Vector2(2,0),1/48)
        walk.advance(pg.Vector2(),.1)
        self.assertEqual(walk.facing,(1,0))
        self.assertEqual(walk.strength,0)

    def test_realm_diagonal_pause_and_stop(self):
        game = self.game
        game.q.patrol.level = 3
        start = game.q.region.pos.copy()
        game.update(pg.Vector2(1, 1), .05)
        distance = start.distance_to(game.q.region.pos)
        self.assertAlmostEqual(distance, 134 * .05)
        self.assertAlmostEqual(game.walk.distance, distance)
        self.assertEqual(game.walk.facing, (1, 1))
        self.assertGreater(game.walk.strength, 0)
        game.journal = True
        game.update(pg.Vector2(-1, 0), .05)
        self.assertAlmostEqual(game.walk.distance, distance)
        self.assertEqual(game.walk.facing, (1, 1))
        game.journal = False
        for _ in range(3):
            game.update(pg.Vector2(), .04)
        self.assertEqual(game.walk.strength, 0)
