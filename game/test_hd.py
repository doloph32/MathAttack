"""High-DPI browser rendering with SDL's virtual display and the shipped fonts."""
import json
import os
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
import pygame as pg
import chapter_ui as ui
import hd
import main
import preferences
import title_menu


class BrowserRendering(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        pg.init()
        for font in (ui.font, main.battle_art.font, main.phrase):
            font.cache_clear()
            cls.addClassCleanup(font.cache_clear)

    @classmethod
    def tearDownClass(cls):
        pg.quit()

    def setUp(self):
        web = SimpleNamespace(platform="emscripten")
        self.enterContext(patch.object(ui, "sys", web))
        self.enterContext(patch.object(preferences, "sys", web))

    def test_pixel_budget(self):
        self.assertEqual(preferences.backing_size((390,844),3), (1170,2532))
        self.assertEqual(preferences.backing_size((1280,720),1.25), (1600,900))
        self.assertEqual(preferences.backing_size((2560,1440),2), (3840,2160))

    def test_nested_art_uses_original_pixels_and_does_not_leak_between_frames(self):
        canvas = hd.Canvas((20,12))
        screen = pg.Surface((50,30))
        field = pg.Surface((1,1))
        field.fill("blue")
        preview = pg.Surface((3,1))
        for x,color in enumerate(("red","green","white")):
            preview.set_at((x,0),color)
        hd.backdrop(canvas,field)
        panel = canvas.subsurface(2,2,16,8)
        hd.backdrop(panel.subsurface(2,0,8,8),preview)
        canvas.present(screen)
        expected = pg.transform.scale(preview,(20,20))
        for x in range(20):
            self.assertEqual(screen.get_at((10+x,15)),expected.get_at((x,10)))
        self.assertEqual(screen.get_at((31,15)),pg.Color("blue"))
        hd.backdrop(canvas,field)
        canvas.present(screen)
        self.assertEqual(screen.get_at((10,15)),pg.Color("blue"))

    def test_smooth_preview_preserves_rows_and_surrounding_pixels(self):
        preview = pg.Surface((4,3))
        for y,color in enumerate(("red","green","blue")):
            preview.fill(color,(0,y,4,1))
        canvas = hd.Canvas((40,30))
        screen = pg.Surface((80,60))
        field = pg.Surface((1,1))
        hd.backdrop(canvas,field)
        hd.backdrop(canvas.subsurface(6,5,20,15),preview,pg.transform.smoothscale)
        canvas.present(screen)
        expected = pg.Surface(screen.get_size())
        expected.blit(pg.transform.smoothscale(preview,(40,30)),(12,10))
        self.assertEqual(pg.image.tobytes(screen,"RGB"),pg.image.tobytes(expected,"RGB"))

    def test_browser_reuses_type_but_updates_the_scene_and_layout(self):
        frames = []
        def present(data):
            frames.append(json.loads(data))
            return True

        window = SimpleNamespace(briarbellFrame=present)
        self.enterContext(patch("platform.window",window,create=True))
        self.enterContext(patch.object(hd,"sys",SimpleNamespace(platform="emscripten")))
        canvas = hd.Canvas((100,60))
        self.assertEqual(canvas.get_masks(),hd.RGBA)
        field = pg.Surface((48,27),0,32,(*hd.RGBA[:3],0))
        crop = field.subsurface(5,4,24,12)
        for size,msg in [((200,120),"Pip"),((200,120),"Pip"),
                         ((300,180),"Pip"),((300,180),"Map"),((300,180),"")]:
            hd.backdrop(canvas.subsurface(10,8,80,40),crop)
            if msg:
                ui.text(canvas,msg,30,12)
            self.assertTrue(canvas.present(pg.Surface(size)))
            self.assertIsNone(canvas.overlay)
        images,labels = frames[0]
        self.assertEqual(images[0],[crop._pixels_address,48,24,12,True,20,16,160,80,False])
        self.assertEqual(len(labels),1)
        self.assertIsNone(frames[1][1])
        self.assertEqual(frames[2][0][0][5:9],[30,24,240,120])
        self.assertEqual(len(frames[2][1]),1)
        self.assertEqual(len(frames[3][1]),1)
        self.assertEqual(frames[4][1],[])

    def test_title_shade_and_software_fallback(self):
        canvas = hd.Canvas((50,30))
        gradient = pg.Surface(canvas.get_size(),pg.SRCALPHA)
        gradient.fill((8,11,33,159))
        field = pg.Surface((5,3))
        field.fill("white")
        screen = pg.Surface(canvas.get_size())
        hd.backdrop(canvas,field)
        hd.title_shade(canvas,gradient)
        self.assertEqual(canvas.get_at((10,10)),gradient.get_at((10,10)))
        canvas.browser_draw = lambda data: False
        self.assertFalse(canvas.present(screen))
        self.assertIsNone(canvas.browser_draw)
        expected = pg.transform.scale(field,screen.get_size())
        expected.blit(gradient,(0,0))
        self.assertEqual(screen.get_at((10,10)),expected.get_at((10,10)))

    def test_type_is_rasterized_at_output_resolution_and_respects_modals(self):
        canvas = hd.Canvas((200,80))
        screen = pg.Surface((400,160))
        for style in ui.WEB_FONTS:
            canvas.fill("black")
            ui.text(canvas,"Briarbell",20,10,20,"white",style)
            canvas.present(screen)
            expected = pg.Surface(screen.get_size())
            w,h = ui.font(20,style).size("Briarbell")
            glyphs = ui.font(40,style).render("Briarbell",True,"white")
            expected.blit(glyphs,glyphs.get_rect(center=(40+w,20+h)))
            self.assertEqual(pg.image.tobytes(screen,"RGB"),pg.image.tobytes(expected,"RGB"))
        ui.text(canvas,"Covered",20,10)
        ui.veil(canvas)
        canvas.fill("black")
        canvas.present(screen)
        self.assertFalse(any(pg.image.tobytes(screen,"RGB")))

    def test_zoom_resize_and_touch_use_css_layout(self):
        window = SimpleNamespace(innerWidth=900,innerHeight=500,devicePixelRatio=1.5)
        self.enterContext(patch("platform.window",window,create=True))
        folder = Path(self.enterContext(tempfile.TemporaryDirectory()))
        app = main.Application(folder/"save.json",folder/"prefs.json")
        self.addCleanup(app.close)
        app.frame(.01)
        self.assertIsNone(app.panel)
        self.assertEqual(app.screen.get_size(),(1350,750))
        window.devicePixelRatio = 2
        app.frame(.01)
        self.assertEqual(app.screen.get_size(),(1800,1000))
        self.assertIsNone(app.panel)
        window.innerWidth,window.innerHeight = 600,333
        window.devicePixelRatio = 3
        app.frame(.01)
        self.assertEqual(app.canvas.get_width(),960)
        window.innerWidth,window.innerHeight = 360,740
        app.frame(.01)
        self.assertTrue(app.panel.tall)
        rect = next(r for r,a in app.panel.buttons if a==title_menu.menu_rect(0).center)
        w,h = app.canvas.get_size()
        for event in (pg.FINGERDOWN,pg.FINGERUP):
            app.event(pg.event.Event(event,x=rect.centerx/w,y=rect.centery/h,finger_id=1))
        app.frame(.01)
        self.assertIsNotNone(app.game)


if __name__=="__main__":
    unittest.main()
