"""Frostfall Pass: walk the valley, restore its three watchfires and lift the siege."""
from collections import deque
import math

import pygame as pg

WIDTH, HEIGHT = 1600, 640
FOES = [
    ((288, 248), "Rime slime", 46, 7, "#68e3fc"),
    ((718, 482), "Dusk bat", 64, 9, "#9892ff"),
    ((896, 238), "Glacier imp", 82, 11, "#4ccfc6"),
    ((1395, 355), "Winter king", 124, 15, "#639fe3"),
]
BEACONS = [(405, 190), (900, 530), (1060, 182)]
NAMES = ("Pinewatch", "Mirror Lake", "Starspire")
LOCKS = (
    ("Count the sparks", "8   +   7   +   5", 20, "Start by adding 8 and 7, then add 5."),
    ("Read the reflection", "6   ×   5   −   8", 22, "Six groups of five make 30. Take away eight."),
    ("Find the missing number", "3   ×   ?   +   4   =   31", 9, "Subtract 4 from 31, then divide by 3."),
)
GUIDE = (180, 315)
CHESTS = [(185, 525), (680, 188), (1490, 500)]
BRIDGES = ((230, 300), (470, 540))
GATE = (320, 400)
ICE = "#9ef2ff"
GOLD = "#ffcc67"
INK = "#19203d"
V = pg.Vector2


def traversable(x, y, opened):
    if not (30 <= x <= 1570 and 150 <= y <= 585):
        return False
    if 470 <= x < 600:
        return any(a <= y <= b for a,b in BRIDGES)
    if 1150 <= x < 1220:
        return opened and GATE[0] <= y <= GATE[1]
    return True


def route(origin, dest):
    """Give the next reachable waypoint, including the return trip across the river."""
    x, y = origin
    dx, dy = dest
    if 470 <= x < 600:
        return (615 if dx>=600 else 455, y), "River crossing"
    if 1150 <= x < 1220:
        return (1235 if dx>=1220 else 1135, y), "Keep gate"
    if x >= 1220 and dx < 1150:
        return (1120, 360), "Keep gate"
    if (x < 470 and dx >= 600) or (x >= 600 and dx < 470):
        crossing = min((265, 505), key=lambda v: math.hypot(x-535, y-v)+math.hypot(dx-535, dy-v))
        return (535, crossing), "North bridge" if crossing == 265 else "South bridge"
    if x < 1150 and dx >= 1220:
        return (1185, 360), "Keep gate"
    return dest, None


def halo(s, point, radius, rgb):
    lamp = pg.Surface((2*radius, 2*radius))
    for k in range(radius, 0, -2):
        pg.draw.circle(lamp, [int(c*(1-k/radius)**2) for c in rgb], (radius, radius), k)
    s.blit(lamp, (point[0]-radius, point[1]-radius), special_flags=pg.BLEND_RGB_ADD)


def beacon(s, x, y, active, ready, t):
    rect, poly = pg.draw.rect, pg.draw.polygon
    color = GOLD if active else ICE if ready else "#818cab"
    for width, height, c in ((14, 38, INK), (8, 37, "#536485"), (3, 34, color)):
        rect(s, c, (x-width//2, y-height, width, height))
    for dy, w in ((-6, 26), (-12, 20), (-37, 24), (-43, 30)):
        rect(s, INK, (x-w//2, y+dy, w, 6))
        rect(s, "#b0ceec", (x-w//2, y+dy, w, 2))
    for sign in (-1, 1):
        poly(s, INK, [(x+sign*14, y-41), (x+sign*17, y-56), (x+sign*7, y-41)])
    h = y-58+round(math.sin(t*3)*2)
    for size, c in ((11, INK), (9, color), (4, "#fffbea" if active or ready else "#445376")):
        poly(s, c, [(x, h-size-3), (x+size,h), (x,h+size+3), (x-size,h)])
    if ready or active:
        halo(s, (x,h), 44, (152,76,8) if active else (0,76,106))
        for j in range(9):
            v = int((t*21+j*8)%70)
            rect(s, color, (x+int(10*math.sin(j+t)), h-v, 2, 2))


def owl(s, x, y, t, met):
    y -= 23 + round(3*math.sin(t*3))
    for sign in (-1, 1):
        tip = (x+sign*22, y+int(math.sin(t*7)*7))
        pg.draw.polygon(s, "#7aa2cb", [(x+sign*6,y-6), tip, (x+sign*8,y+9)])
        pg.draw.line(s, "#fcf3d3", (x+sign*6,y-6), tip, 2)
    pg.draw.ellipse(s, INK, (x-13,y-14,26,30))
    pg.draw.ellipse(s, "#b7daef", (x-11,y-12,22,26))
    for a in (-5,5):
        pg.draw.circle(s, "#fff6df", (x+a,y-3), 6)
        pg.draw.circle(s, INK, (x+a,y-3), 3)
        pg.draw.circle(s, "#ffffff", (x+a+1,y-4), 1)
    pg.draw.polygon(s, GOLD, [(x-3,y),(x+3,y),(x,y+5)])
    pg.draw.rect(s, "#ca3549", (x-10,y+6,20,4))
    if not met:
        pg.draw.rect(s, INK, (x-3,y-32,6,15))
        pg.draw.rect(s, GOLD, (x-2,y-31,4,8))
        pg.draw.rect(s, GOLD, (x-2,y-21,4,3))


def chest(s, x, y, opened):
    pg.draw.rect(s, INK, (x-14,y-16,28,16))
    pg.draw.rect(s, "#924332", (x-12,y-13,24,11))
    if not opened:
        pg.draw.rect(s, "#d18542", (x-12,y-16,24,5))
        for a in (-10,7):
            pg.draw.rect(s, GOLD, (x+a,y-16,3,14))
        pg.draw.rect(s, GOLD, (x-3,y-11,6,6))
        halo(s, (x,y-11), 28, (75,35,4))
    else:
        pg.draw.rect(s, INK, (x-12,y-18,24,10))


class Frostfall:
    def __init__(self):
        self.pos = V(110, 360)
        self.lit = set()
        self.treasures = set()
        self.met = self.visited = False
        self.background = None
        self.lock = None
        self.entry = ""
        self.hint = False
        self.burst = 0
        self.trail = deque(maxlen=13)
        self.camera = (0, 0)
        self.frame = pg.Surface((480,270))

    def switch(self, q):
        if len(q.done) != 4:
            q.say("Finish the four coronation quests to unlock Frostfall Pass.")
            return
        p = q.patrol
        p.second = not p.second
        if p.second:
            q.say("A snow owl is waiting by the path. Press {E} beside her to talk." if not self.visited
                  else "Welcome back to the pass. {J} opens your map.")
            self.visited = True
        else:
            q.say("Welcome back to Briarbell. Press {L} to return to the pass.")

    def update(self, q, d, dt):
        q.timer -= dt
        self.burst = max(0,self.burst-dt)
        if not d:
            return
        step = d.normalize()*115*q.travel.speed()*min(dt, .05)
        # Slide along banks and walls. A diagonal step cannot clip through the shoreline.
        x, y = self.pos
        opened = len(self.lit) == 3
        if traversable(x+step.x, y, opened):
            self.pos.x += step.x
        if traversable(self.pos.x, y+step.y, opened):
            self.pos.y += step.y
        if not self.trail or self.pos.distance_to(self.trail[-1]) > 10:
            self.trail.append(self.pos.copy())

    def target(self, q):
        p = q.patrol
        foe = p.nearest(self.pos)
        if foe is not None:
            return "Battle", foe
        if self.pos.distance_to(GUIDE) < 36:
            return "Talk to Lumi", 0
        for i, spot in enumerate(BEACONS):
            if self.pos.distance_to(spot) < 35 and i not in self.lit:
                return "Inspect beacon", i
        for i, spot in enumerate(CHESTS):
            if i not in self.treasures and self.pos.distance_to(spot) < 30:
                return "Open chest", i
        if 1115 < self.pos.x < 1150 and 315 < self.pos.y < 405 and len(self.lit)<3:
            return "Inspect gate", 0

    def interact(self, q):
        target = self.target(q)
        if not target:
            return
        action, i = target
        if action == "Battle":
            if i == 3 and len(self.lit) < 3:
                q.say("All three watchfires must burn before the king can be challenged.")
            else:
                q.patrol.start(i, q)
        elif action == "Inspect beacon":
            if i not in q.patrol.defeated:
                q.say(f"The {FOES[i][1]} guards this fire. Defeat it to release the rune.")
            else:
                self.lock = i
                self.entry = ""
                self.hint = False
        elif action == "Open chest":
            self.treasures.add(i)
            if i == 0:
                q.travel.coins += 16
                q.say("A traveller's purse. You found 16 crowns!")
            else:
                item = ("", "Red potion", "Honey loaf")[i]
                q.travel.bag[item] = q.travel.bag.get(item,0)+1
                q.say(f"Found a {item} in the snow. Press {{I}} to see your supplies.")
        elif action == "Talk to Lumi":
            self.met = True
            if 3 in q.patrol.defeated:
                q.say("Lumi    /    I can hear Briarbell's bells again. Spring is coming, Pip!")
            elif len(self.lit) == 3:
                q.say("Lumi    /    The gates have opened. Face the Winter King in the east courtyard!")
            else:
                q.say("Lumi    /    Free each beacon from its guardian, then solve its rune. {J} opens my map.")
        else:
            q.say("Three dark sockets in the gate. Light all three beacons to lift the seal.")

    def answer(self, event, q):
        i = self.lock
        if event.key == pg.K_ESCAPE:
            self.lock = None
        elif event.key == pg.K_BACKSPACE:
            self.entry = self.entry[:-1]
        elif event.key in (pg.K_RETURN, pg.K_KP_ENTER) and self.entry:
            if int(self.entry) == LOCKS[i][2]:
                self.lit.add(i)
                self.burst = 1
                self.spark = BEACONS[i]
                self.lock = None
                q.travel.coins += 10
                q.say(f"{NAMES[i]} burns again! +10 crowns. " +
                      ("The keep is open to the east." if len(self.lit)==3 else "Press {J} to see the other fires."))
            else:
                self.hint = True
            self.entry = ""
        elif getattr(event, "unicode", "").isdecimal() and len(self.entry)<4:
            self.entry += event.unicode

    def objective(self, q):
        # Finish nearby watchfires first, even when the player takes the north bridge.
        p = q.patrol
        pending = [(NAMES[i], spot) if i in p.defeated else (FOES[i][1], FOES[i][0])
                   for i,spot in enumerate(BEACONS) if i not in self.lit]
        if pending:
            return min(pending, key=lambda obj: self.pos.distance_to(obj[1]))
        if 3 not in p.defeated:
            return "Winter King", FOES[3][0]
        return None

    def draw(self, q, t, moving, left):
        if self.background is None:
            from frost_art import FrostArt
            self.background = FrostArt()
        s = self.frame
        p = q.patrol
        # Let the skyline rise into view near the north bank.
        cx = max(0, min(WIDTH-480, round(self.pos.x)-240))
        cy = max(0, min(HEIGHT-270, round(self.pos.y)-158))
        self.camera = (cx,cy)
        won = 3 in p.defeated
        self.background.draw(s, self.camera, t, self.lit, won)
        for j, (x,y) in enumerate(self.trail):
            if not 455<x<620:
                pg.draw.ellipse(s, "#88a5c3", (x-cx-2,y-cy+(j%2)*4,5,3))
        objects = [(GUIDE, "owl", 0), (self.pos, "hero", 0)]
        objects.extend((spot,"beacon",i) for i,spot in enumerate(BEACONS))
        objects.extend((spot,"chest",i) for i,spot in enumerate(CHESTS))
        objects.extend((foe[0],"foe",i) for i,foe in enumerate(FOES) if i not in p.defeated)
        for point, kind, i in sorted(objects,key=lambda row: row[0][1]+(20 if row[1]=="hero" else 0)):
            x, y = round(point[0])-cx, round(point[1])-cy
            if not (-60<x<540 and -10<y<365):
                continue
            pg.draw.ellipse(s, "#6d86a8", (x-16,y-5,32,8))
            if kind=="hero":
                hero = pg.transform.flip(p.hero,left,False)
                bob = int(abs(math.sin(t*12))*3) if moving else 0
                s.blit(hero, (x-16,y-48-bob))
                pg.draw.circle(s, "#ff7495", (x-8,y-37-bob), 3)
                pg.draw.circle(s, "#fff3a9", (x-8,y-37-bob), 1)
            elif kind=="owl":
                owl(s,x,y,t,self.met)
            elif kind=="beacon":
                beacon(s,x,y,i in self.lit,i in p.defeated,t)
            elif kind=="chest":
                chest(s,x,y,i in self.treasures)
            else:
                img = p.ice_images[i]
                if i==3:
                    img = pg.transform.scale_by(img,1.42)
                s.blit(img,img.get_rect(midbottom=(x,y-int(3*math.sin(4*t)))))
        if self.burst:
            x, y = self.spark
            r = (1-self.burst)*78
            for j in range(32):
                angle = j*math.tau/32
                scale = 1 if j%2 else .72
                pg.draw.circle(s, GOLD if j%2 else "#fff7d0",
                               (x-cx+math.cos(angle)*r*scale,y-cy-56+math.sin(angle)*r*scale),
                               1+round(self.burst*2))
        for j in range(round(q.prefs.density*(32 if won else 80))):
            sx = int(j*133-cx-t*(5+j%9)+5*math.cos(j+t))%480
            sy = int(j*67-cy+t*(14+j%20))%270
            pg.draw.circle(s, "#ffdd93" if won else "#fafaff", (sx,sy),1+(j%14==0))
        return s


