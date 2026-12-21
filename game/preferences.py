"""User preferences live beside the checkpoint and survive a new adventure."""
import json
import os
import sys
from pathlib import Path
from tempfile import NamedTemporaryFile
import pygame as pg

import checkpoint

ACTIONS = {
    "W": "Walk up", "A": "Walk left", "S": "Walk down", "D": "Walk right",
    "E": "Interact", "J": "Journal / map", "I": "Inventory", "M": "Maths", "L": "Travel",
}
DEFAULT_KEYS = {name:name for name in ACTIONS}
SIZES = ((800,450), (960,540), (1200,675), (1280,720), (1600,900), (1920,1080))
CHOICES = {
    "master": tuple(range(0,101,5)),
    "music": tuple(range(0,101,5)),
    "effects": tuple(range(0,101,5)),
    "chimes": (False,True),
    "filter": ("Pixel sharp","Smooth"),
    "particles": ("Off","Reduced","Full"),
    "fullscreen": (False,True),
    "width": tuple(w for w,h in SIZES),
    "fps": (30,60,90,120),
}
DEFAULTS = dict(master=80, music=50, effects=85, chimes=True, filter="Pixel sharp",
                particles="Full", fullscreen=False, width=1200, fps=60)


class Preferences:
    def __init__(self,path=None):
        self.path = Path(path) if path else checkpoint._file(None).with_name("settings.json")
        self.values = DEFAULTS.copy()
        self.keys = DEFAULT_KEYS.copy()
        self.error = ""

    def load(self):
        try:
            data = json.loads(self.path.read_text(encoding="utf-8"))
            if not isinstance(data,dict):
                raise ValueError
        except FileNotFoundError:
            return
        except (OSError,ValueError,RecursionError):
            self.error = "Couldn't read settings. Using defaults."
            return
        for name, values in CHOICES.items():
            value = data.get(name)
            if type(value) is type(DEFAULTS[name]) and value in values:
                self.values[name] = value
        keys = data.get("keys")
        if (isinstance(keys,dict) and keys.keys()==DEFAULT_KEYS.keys()
                and all(self.valid_letter(v) for v in keys.values())
                and len(set(keys.values()))==len(keys)):
            self.keys.update(keys)

    def save(self):
        tmp = None
        try:
            self.path.parent.mkdir(parents=True,exist_ok=True)
            with NamedTemporaryFile("w",dir=self.path.parent,encoding="utf-8",delete=False) as f:
                tmp = Path(f.name)
                json.dump(dict(self.values,keys=self.keys),f,indent=2)
            os.replace(tmp,self.path)
            self.error = ""
        except OSError:
            self.error = "Couldn't save settings. Changes apply to this session."
            if tmp:
                try:
                    tmp.unlink(missing_ok=True)
                except OSError:
                    pass

    @staticmethod
    def valid_letter(letter):
        return isinstance(letter,str) and len(letter)==1 and "A"<=letter<="Z" and letter!="R"

    def bind(self,action,key):
        # Swap an existing assignment, so every action always has a usable key.
        letter = chr(key).upper() if pg.K_a<=key<=pg.K_z else ""
        if not self.valid_letter(letter):
            return False
        for name,old in self.keys.items():
            if old==letter:
                self.keys[name] = self.keys[action]
                break
        self.keys[action] = letter
        return True

    def translate(self,event):
        if not pg.K_a <= event.key <= pg.K_z:
            return event
        letter = chr(event.key).upper()
        if letter=="R":
            return event
        action = next((name for name,v in self.keys.items() if v==letter),None)
        key = ord(action.lower()) if action else pg.K_UNKNOWN
        return pg.event.Event(event.type,dict(event.dict,key=key))

    def movement(self,pressed):
        def held(name,arrow):
            return int(pressed[ord(self.keys[name].lower())] or pressed[arrow])
        return pg.Vector2(held("D",pg.K_RIGHT)-held("A",pg.K_LEFT),
                          held("S",pg.K_DOWN)-held("W",pg.K_UP))

    def volume(self,channel):
        return self.values["master"] * self.values[channel] / 10000

    def apply_sound(self,chimes):
        chimes.enabled = self.values["chimes"]
        chimes.volume = self.volume("effects")

    @property
    def density(self):
        return {"Off":0,"Reduced":.4,"Full":1}[self.values["particles"]]

    @property
    def scale(self):
        return pg.transform.smoothscale if self.values["filter"]=="Smooth" else pg.transform.scale


def available_sizes():
    dw,dh = pg.display.get_desktop_sizes()[0]
    return [s for s in SIZES if s[0]<=dw and s[1]+48<=dh] or [SIZES[0]]


def mobile_display():
    return sys.platform in ("android","ios") or pg.display.get_driver() in ("android","uikit")


def managed_display():
    return sys.platform=="emscripten" or mobile_display()


def backing_size(css_size,ratio):
    """Resolve CSS pixels to device pixels, limiting giant canvases to 4K area."""
    w,h = css_size
    scale = min(max(1,ratio), (3840*2160/(w*h))**.5)
    return max(1,round(w*scale)),max(1,round(h*scale))


def browser_size():
    if sys.platform=="emscripten":
        from platform import window
        return max(1,int(window.innerWidth)),max(1,int(window.innerHeight))


def browser_pixels(size):
    from platform import window
    return backing_size(size,float(window.devicePixelRatio))


def set_video(prefs):
    if sys.platform=="emscripten":
        # Pygbag owns the HTML canvas. SDL's resizable desktop window would
        # inherit the square dimensions of the loader's placeholder instead.
        return pg.display.set_mode(browser_pixels(browser_size()))
    sizes = available_sizes()
    v = prefs.values
    size = min(sizes,key=lambda s: abs(s[0]-v["width"]))
    v["width"] = size[0]
    if mobile_display() or v["fullscreen"]:
        return pg.display.set_mode((0,0),pg.FULLSCREEN)
    dw,dh = pg.display.get_desktop_sizes()[0]
    return pg.display.set_mode((min(size[0],dw),min(size[1],max(1,dh-48))),pg.RESIZABLE)


def viewport(screen,canvas_size=(1200,675)):
    # The browser canvas already spans the page. Use the same full rectangle
    # for presentation and pointer mapping, including non-16:9 desktop tabs.
    if sys.platform=="emscripten":
        return screen.get_rect()
    return pg.Rect((0,0),canvas_size).fit(screen.get_rect())


def canvas_point(screen,pos,canvas_size=(1200,675),captured=False):
    """Map the pointer through the same letterbox as the renderer."""
    rect = viewport(screen,canvas_size)
    if not rect.w or not rect.h or (not captured and not rect.collidepoint(pos)):
        return (-1,-1)
    return ((pos[0]-rect.x)*canvas_size[0]//rect.w, (pos[1]-rect.y)*canvas_size[1]//rect.h)

