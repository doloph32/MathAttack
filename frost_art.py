"""Hand-drawn pixel terrain for Frostfall. All distances are in world pixels."""
from functools import lru_cache
from math import cos, sin, tau
import random

import pygame as pg


SIZE = 1600, 640
SNOW = "#e3f7ff"
NIGHT = "#172444"
FIRE = "#ffc375"
ICE = "#78ffef"
BRIDGES = (230, 470)
SHRINES = ((405, 190), (900, 530), (1060, 182))


def _box(s, color, x, y, w, h):
    s.fill(color, (x, y, w, h))


def _line(s, color, a, b, width=1):
    pg.draw.line(s, color, a, b, width)


def _oval(s, color, x, y, w, h):
    pg.draw.ellipse(s, color, (x-w//2, y-h//2, w, h))


def _diamond(s, color, x, y, r):
    pg.draw.polygon(s, color, [(x-r, y), (x, y-r), (x+r, y), (x, y+r)])


@lru_cache(maxsize=24)
def _bloom(color, r):
    light = pg.Surface((r*2, r*2))
    c = pg.Color(color)
    for i in range(r, 0, -1):
        pg.draw.circle(light, c.lerp("black", 1-(1-i/r)**2), (r, r), i)
    return light


def _glow(s, color, x, y, r):
    s.blit(_bloom(color, r), (x-r, y-r), special_flags=pg.BLEND_RGB_ADD)


def _pine(s, rand, x, y, height):
    """Build a fir from overlapping boughs with broken caps of snow."""
    _box(s, NIGHT, x-3, y-height//2, 7, height//2)
    _box(s, "#87556b", x-2, y-height//2, 2, height//2)
    for tier in range(5):
        top = y-height*(tier+2)//6
        half = max(3, height*(6-tier)//22)
        low = top+height//5
        pg.draw.polygon(s, "#14294b", [(x, top-6), (x-half, low), (x+half, low)])
        for step in range(4, 0, -1):
            w = round(step*half/4)
            for side in (-1, 1):
                end = x+side*w
                b = top+height*step//20+rand(-3, 3)
                pg.draw.polygon(s, "#204671", [(x, top-5), (end, b+4), (x, b)])
                _line(s, "#527caa", (x, top-4), (end, b), 4)
                _line(s, "#acd3eb" if side==-1 else "#789ecb", (x, top-6), (end, b-2), 3)
                _box(s, SNOW if side==-1 else "#bed3fa", end-2, b-3, 5, 2)


def _sky():
    """A distant sky, sampled at a fraction of the foreground scroll speed."""
    s = pg.Surface((800, 154))
    rand = random.Random(76).randrange
    for y in range(154):
        _box(s, pg.Color("#111a49").lerp("#b485b7", y/154), 0, y, 800, 1)
    for x in range(800):
        y = round(53+sin(x/63)*13+sin(x/26)*6)
        for j in range(28):
            amount = (1-j/28)**1.7*(.53+.15*cos(x/4))
            s.set_at((x, y-j), s.get_at((x, y-j)).lerp(ICE, amount))
    for _ in range(320):
        _box(s, "#bff9ff", rand(800), rand(95), 1, 1)
    for x in (132, 508):
        pg.draw.circle(s, "#ffedca", (x, 57), 19)
        _glow(s, "#6c5030", x, 57, 50)
    for y, shadow, sun in [(46, "#554c86", "#bd9abd"), (76, "#344472", "#7882b3")]:
        for x in range(-10, 860, 80):
            peak = rand(y, y+42)
            top = (x, peak)
            pg.draw.polygon(s, shadow, [(x-99, 154), top, (x+110, 154)])
            pg.draw.polygon(s, sun, [(x-99, 154), top, (x-28, peak+54)])
            pg.draw.polygon(s, "#adc3e6", [(x-26, peak+25), top, (x+24, peak+22),
                                          (x+3, peak+11), (x, peak+17), (x-6, peak+13)])
    return s


class FrostArt:
    """All expensive terrain is baked once. Moving layers use only the viewport."""

    def __init__(self):
        self.sky = _sky()
        self.ground = pg.Surface(SIZE, pg.SRCALPHA)
        self.rng = random.Random(328)
        self.lamps = []
        self._snowfield()
        self._trails()
        self._river()
        self._woods()
        self._keep()
        self._shrines()
        self._gate()
        self._shadows()

    def _snowfield(self):
        s, rand = self.ground, self.rng.randrange
        _box(s, "#8eb7d7", 0, 116, 1600, 524)
        for _ in range(1150):
            x, y, w = rand(1600), rand(130, 640), rand(14, 109)
            _oval(s, self.rng.choice(["#96bddd", "#9dc5e1", "#89afd4"]), x, y, w, w//4)
        # Icy blue pools, fractured by crossing hairline cracks.
        for x, y, size in [(81, 220, 69), (337, 416, 105), (693, 344, 70),
                           (987, 433, 85), (1420, 525, 81)]:
            for _ in range(24):
                dx, dy = rand(-size, size), rand(-size//3, size//3)
                w = rand(28, 64)
                _oval(s, "#cce9fa", x+dx, y+dy, w, w//2)
                _oval(s, "#637fba", x+dx, y+dy, w-5, w//2-3)
            for _ in range(52):
                dx, dy = rand(-size, size), rand(-size//3, size//3)
                _oval(s, self.rng.choice(["#72a4cf", "#6a93c8", "#78acd5"]),
                      x+dx, y+dy, 46, 10)
            for _ in range(15):
                a, b = x+rand(-size, size), y+rand(-size//3, size//3)
                _line(s, "#afdbee", (a, b), (a+18, b+1))
                _line(s, "#afdbee", (a, b), (a-7, b+5))
        # Low rocks and winter heather clustered on the open snow.
        for _ in range(350):
            x, y = rand(1600), rand(140, 595)
            _oval(s, "#6887b5", x+3, y, 19, 5)
            for _ in range(4):
                dx, dy = x+rand(-9, 8), y+rand(-3, 3)
                _line(s, "#536297", (dx, dy), (dx+rand(-4, 3), dy-rand(2, 7)), 2)
                _box(s, SNOW, dx-1, dy-4, 3, 2)
        for _ in range(170):
            x, y = rand(1600), rand(160, 580)
            _oval(s, "#7d9eca", x+10, y, 43, 9)
            _oval(s, "#a9d3ea", x, y-2, 45, 9)
            _oval(s, "#d5effc", x-2, y-3, 36, 5)

    def _trails(self):
        s, rand = self.ground, self.rng.randrange
        paths = [
            [(13, 369), (110, 360), (180, 315), (288, 248), (351, 241), (405, 190)],
            [(288, 248), (419, 265), (620, 265), (695, 275), (799, 228),
             (896, 238), (982, 222), (1060, 182)],
            [(110, 360), (132, 453), (185, 525), (285, 530), (412, 505),
             (620, 505), (718, 482), (820, 523), (900, 530)],
            [(718, 482), (805, 422), (861, 348), (896, 238)],
            [(900, 530), (1052, 496), (1085, 409), (1132, 360), (1395, 355)],
            [(982, 222), (1035, 313), (1132, 360)],
        ]
        # Flattened, packed snow bordered by ridges and softened footprints.
        for width, dy, color in [(61, 3, "#7496c5"), (58, 0, "#d3ebf6"),
                                 (49, 0, "#b6d6eb"), (30, 0, "#badcf1")]:
            for path in paths:
                for a, b in zip(path, path[1:]):
                    v = pg.Vector2(a)
                    length = int(v.distance_to(b))
                    for n in range(0, length, 6):
                        pos = v.lerp(b, n/length)
                        _oval(s, color, int(pos.x), int(pos.y)+dy, width+rand(-5, 6), width*3//4+rand(-4, 4))
        for path in paths:
            for a, b in zip(path, path[1:]):
                v = pg.Vector2(a)
                length = int(v.distance_to(b))
                for n in range(0, length, 9):
                    p = v.lerp(b, n/length)
                    x, y = int(p.x)+rand(-9, 10), int(p.y)+rand(-10, 11)
                    _oval(s, "#deeffd", x, y, 7, 5)
                    _oval(s, "#98b7d6", x, y-1, 7, 4)
        for _ in range(6400):
            _box(s, self.rng.choice(["#d1edfd", "#82a6cf"]), rand(1600), rand(150, 610), rand(1, 5), 1)

    def _lamp(self, x, y):
        s = self.ground
        _oval(s, "#6d80ab", x+4, y, 19, 5)
        _box(s, NIGHT, x-3, y-35, 7, 36)
        _box(s, "#a96952", x-1, y-34, 2, 33)
        _box(s, NIGHT, x-6, y-43, 13, 15)
        _box(s, FIRE, x-4, y-42, 9, 11)
        _box(s, "#fff6b2", x-2, y-41, 4, 9)
        pg.draw.polygon(s, NIGHT, [(x-10, y-43), (x, y-53), (x+10, y-43)])
        _line(s, SNOW, (x-9, y-44), (x, y-53), 2)
        self.lamps.append((x, y-36))

    def _shadows(self):
        """Blue shadows keep the snow readable beside warm pools of lamplight."""
        filter_map = pg.Surface(SIZE)
        filter_map.fill("#eff7ff")
        for edge in (0, 1600):
            for j in range(130):
                c = pg.Color("#6075a8").lerp("#eff7ff", 1-(1-j/130)**2)
                x = j if edge == 0 else 1599-j
                _box(filter_map, c, x, 0, 1, 640)
        for y in (110, 620):
            for j in range(116):
                mix = 1-(1-j/116)**2
                c = pg.Color("#7985b4").lerp("white", mix)
                filter_map.fill(c, (0, y+(j if y==110 else -j), 1600, 1),
                                special_flags=pg.BLEND_RGB_MULT)
        shadows = pg.Surface(SIZE)
        shadows.fill("white")
        color = "#b0bedd"
        # Silhouettes cast by the trees at the north and west boundaries.
        for x in range(0, 1600, 21):
            if 450<x<585:
                continue
            for dy in (0, 15, 24):
                a = x + dy
                h = self.rng.randrange(30, 65)
                pg.draw.polygon(shadows,color,[(a-20,134+dy),(a+20,134+dy),(a+h,134+dy+h)])
        for y in range(174, 608, 42):
            for dx in (0, 23, 41):
                pg.draw.polygon(shadows,color,[(dx,y-24),(dx,y+16),(dx+69,y+45)])
        for x,y in self.lamps:
            _line(shadows,color,(x+2,y+36),(x+25,y+50),4)
            _oval(shadows,color,x+25,y+50,13,7)
        for y in (190,314,496,596):
            pg.draw.polygon(shadows,color,[(1222,y-62),(1256,y-21),(1256,y+41),(1222,y)])
        shadows = pg.transform.gaussian_blur(pg.transform.scale(shadows,(800,320)),2)
        self.ground.blit(pg.transform.scale(shadows,SIZE),(0,0),special_flags=pg.BLEND_RGB_MULT)
        self.ground.blit(filter_map,(0,0),special_flags=pg.BLEND_RGB_MULT)

    def _river(self):
        s, rand = self.ground, self.rng.randrange
        _box(s, "#204067", 470, 116, 130, 524)
        for x in range(470, 600):
            light = sin((x-470)/130*3.14)**.6
            c = pg.Color("#1e355c").lerp("#287f95", light)
            _box(s, c, x, 116, 1, 524)
        for _ in range(950):
            x, y = rand(471, 597), rand(122,640)
            _oval(s, self.rng.choice(["#306591", "#387f9a", "#236382"]), x, y, rand(3, 14), rand(3, 24))
        for x in (470, 600):
            for y in range(128, 640, 6):
                _oval(s, "#376091", x, y, 23, 15)
                _oval(s, "#96deef", x, y-3, rand(12, 20), 14)
                _oval(s, SNOW, x, y-7, 13, 10)
        # A foaming waterfall marks the head of the gorge.
        for x in range(470,600):
            h = rand(30,46)
            _box(s, self.rng.choice(["#71cde8", "#6bb5e0", "#5386b8"]), x, 115, 1, h)
            _box(s, "#95e3f2", x, 115, 1, rand(2,10))
            if x % 5==0:
                _oval(s, "#b1e6f5", x, 150+rand(1,10), 13, rand(5,11))
        for y in BRIDGES:
            _box(s, NIGHT, 470, y+51, 130, 32)
            for x in range(452, 618, 9):
                _box(s, "#462f42", x, y, 10, 70)
                _box(s, self.rng.choice(["#ad6e55", "#945a4c", "#84535b"]), x, y, 8, 69)
                _box(s, "#d48f61", x, y, 1, 69)
                for _ in range(4):
                    _box(s, "#734956", x+rand(2, 7), y+rand(8, 54), 1, rand(2, 8))
                for b in (y, y+61):
                    _box(s, NIGHT, x+4, b+4, 2, 2)
                    _box(s, "#c0d8e8", x, b, 9, rand(1, 6))
            for b in (y, y+70):
                _box(s, NIGHT, 449, b-8, 176, 5)
                _box(s, "#996158", 449, b-7, 176, 2)
                _box(s, SNOW, 449, b-10, 176, 3)
                for x in range(450, 625, 34):
                    _box(s, NIGHT, x-3, b-16, 7, 17)
                    _box(s, SNOW, x-4, b-16, 9, 3)
                self._lamp(450, b)
                self._lamp(621, b)

    def _woods(self):
        s, rand = self.ground, self.rng.randrange
        # Leave room for the river in the distant tree line.
        for x in range(0, 1599, 18):
            if x < 478 or x > 596:
                _pine(s, rand, x, rand(127, 152), rand(42, 100))
        for x in (8, 1594):
            for y in range(200, 635, 37):
                _pine(s, rand, x, y, rand(57, 105))
        for x in range(0, 1600, 17):
            if not 465 < x < 602:
                _pine(s, rand, x, 653, rand(45, 84))
        # A pair of camp lanterns amid the snowdrifts.
        for x,y in [(63, 338), (144, 406), (220, 294), (347, 493),
                    (770, 255), (817, 453), (964, 285), (1100, 480)]:
            self._lamp(x, y)

    def _tower(self, x, y, w, h):
        s = self.ground
        _box(s, NIGHT, x-w, y-h, w*2, h)
        for i in range(h//10):
            for j in range(0, 2*w-11, 14):
                c = self.rng.choice(["#535884", "#4e5786", "#5e6594"])
                _box(s, c, x-w+j+1+(i%2)*2, y-h+i*10, 13, 9)
        _box(s, "#7788ae", x-w, y-h, 4, h)
        _box(s, NIGHT, x+w-8, y-h, 9, h)
        _box(s, NIGHT, x-w-4, y-h-3, w*2+8, 7)
        _box(s, SNOW, x-w-4, y-h-5, w*2+8, 4)
        for dx in range(-w+5,w-9,13):
            _box(s,NIGHT,x+dx,y-h+11,9,17)
            _box(s,FIRE,x+dx+2,y-h+13,4,12)
            _glow(s,"#b85721",x+dx+4,y-h+18,14)
        for dx in range(-w,w,15):
            _box(s, "#41456e", x+dx, y-h-14, 9, 12)
            _box(s, SNOW, x+dx-1, y-h-16, 11, 4)
        if h > 68:
            pg.draw.polygon(s, "#792f53", [(x-10,y-h+39),(x+10,y-h+39),(x+10,y-18),(x,y-10),(x-10,y-18)])
            _diamond(s, FIRE, x, y-h+52, 6)
            _diamond(s, "#792f53", x, y-h+52, 3)

    def _keep(self):
        s, rand = self.ground, self.rng.randrange
        for j in range(34):
            y = 156+j*13
            for x in range(1222, 1600, 25):
                a = x + (j%2)*12
                _box(s, self.rng.choice(["#879dc1", "#9db3d4", "#9cb5d0"]), a, y, 24, 12)
                _box(s,"#c9def5",a,y,24,1)
        for _ in range(200):
            _oval(s, "#bdd9f0", rand(1222,1580), rand(177,580),rand(7,45),rand(4,10))
        for w, c in [(195, "#485780"), (185, "#b5d9ee"), (180, "#637ca1"), (156, "#879dc1")]:
            _oval(s,c,1395,355,w,w*3//4)
        for i in range(12):
            a = i*tau/12
            _diamond(s, "#9fc9ec", 1395+int(84*cos(a)),355+int(62*sin(a)),4)
        self._tower(1395, 158, 149, 90)
        for x in [1260,1335,1455,1530]:
            self._tower(x,162,25,110)
            pg.draw.polygon(s,NIGHT,[(x-30,47),(x,3),(x+30,47)])
            pg.draw.polygon(s,"#575880",[(x-30,47),(x,3),(x-5,47)])
        _box(s,NIGHT,1371,119,48,42)
        pg.draw.circle(s,NIGHT,(1395,119),24)
        _box(s,"#5c344e",1375,119,40,42)
        _box(s,"#573851",1226,352,91,16)
        _box(s,FIRE,1226,355,91,1)
        _box(s,FIRE,1226,364,91,1)
        for x in (1357,1433):
            self._lamp(x,171)

    def _shrines(self):
        s = self.ground
        for x,y in SHRINES:
            for w,c in [(90,"#394e7b"),(85,"#94bbcf"),(71,"#566890"),(54,"#a3c6df")]:
                _oval(s,c,x,y,w,w//2)
            for i in range(12):
                a = i*tau/12
                _diamond(s,ICE,x+int(31*cos(a)),y+int(15*sin(a)),2)

    def _gate(self):
        s,rand = self.ground,self.rng.randrange
        for start,end in [(115,320),(402,640)]:
            _box(s,NIGHT,1150,start,70,end-start)
            for y in range(start,end-10,10):
                for x in (1152,1174,1196):
                    _box(s, self.rng.choice(["#444e7b","#545f92","#41436e"]),x,y,21,9)
                _box(s,"#99b4c7",1150,y,4,9)
        for y in (190,314,496,596):
            self._tower(1185,y,38,81)
        for y in (319,422):
            self._lamp(1143,y)
        self.closed = pg.Surface((70,80))
        self.closed.fill(NIGHT)
        for x in range(0,70,7):
            _box(self.closed,"#64364e",x,0,6,80)
        for y in (4,18,59,74):
            _box(self.closed,"#3c344d",0,y,70,5)
        _diamond(self.closed,NIGHT,35,40,23)

    def draw(self,surface,camera,t,lit,won):
        left,top = map(int,camera)
        surface.fill(NIGHT)
        if top<154:
            surface.blit(self.sky,(-left//4,-top))
        surface.blit(self.ground,(0,0),(left,top,480,270))
        if left<600 and left+480>470:
            for j in range(225):
                x = 482+j*17%106
                y = int(j*83+t*(13+j%35))%640
                if y>=159 and not (216<y<307 or 456<y<547):
                    _box(surface,"#6dbdd1",x-left,y-top,2,j%7+1)
            for j in range(40):
                x = 477 + (j*17)%118
                y = 115 + (int(t*52)+j*7)%32
                _box(surface, SNOW, x-left, y-top, 1, 5)
        for x,y in self.lamps:
            if -44<x-left<524 and -44<y-top<314:
                _glow(surface,"#ff983c",x-left,y-top,34+int(2*sin(t*4+x)))
                _glow(surface,"#6e3610",x-left,y-top+35,54)
        if len(lit)<3:
            surface.blit(self.closed,(1150-left,320-top))
        for j in range(3):
            x,y = 1172+j*13-left,360-top
            if len(lit)==3:
                y -= 48
            _diamond(surface,FIRE if j in lit else "#5a7ba6",x,y,5)
            if j in lit:
                _glow(surface,"#ad6124",x,y,16)
        for j in lit:
            x,y = SHRINES[j]
            _glow(surface,"#7a4e22",x-left,y-top,58)
        if won:
            _glow(surface,"#e69754",1395-left,135-top,90)

