"""Briarbell at dusk. Original pixel landscape for the title menu."""
from math import cos, sin
from functools import lru_cache
from random import Random

import pygame as pg
import hd

W, H, SHORE = 480, 270, 171
INK = "#101328"


# Once the landscape is built, every firefly uses the same small bloom.
@lru_cache(maxsize=1)
def _bloom(radius, rgb):
    bloom = pg.Surface((radius*2, radius*2))
    for r in range(radius, 0, -1):
        color = [round(c*(1-r/radius)**2) for c in rgb]
        pg.draw.circle(bloom, color, (radius, radius), r)
    return bloom


def _halo(s, x, y, radius, rgb):
    s.blit(_bloom(radius, rgb), (x-radius, y-radius), special_flags=pg.BLEND_RGB_ADD)


class TitleArt:
    def __init__(self):
        from patrol import figure
        self.rng = Random(183)
        self.frame = pg.Surface((W,H))
        self.sky = self.frame.copy()
        self._horizon()
        self._castle()
        self._lake()
        self.hero = figure(4)
        self.hero.fill((210,206,232,255), special_flags=pg.BLEND_RGBA_MULT)
        self.front = pg.Surface((W,H), pg.SRCALPHA)
        self._headland()
        self._shade()
        self.stars = [(self.rng.randrange(220,457), self.rng.randrange(4,73))
                      for _ in range(27)]

    def _horizon(self):
        s, rand = self.sky, self.rng.randrange
        colors = [(0,"#181f50"),(59,"#665c9e"),(90,"#d47798"),
                  (125,"#ffad82"),(171,"#ffe7a0")]
        for (a,c),(b,d) in zip(colors,colors[1:]):
            for y in range(a,b):
                s.fill(pg.Color(c).lerp(d,(y-a)/(b-a)), (0,y,W,1))
        for _ in range(265):
            s.fill(self.rng.choice(["#8d94cf","#e3e5ff","#ffe7ac"]),
                   (rand(W),rand(80),1,1))
        # Warm moon, wisps and the last pink rim light over the ridge.
        _halo(s,294,67,84,(144,78,20))
        _halo(s,293,129,166,(76,54,13))
        pg.draw.circle(s,"#ffcf91",(294,67),27)
        pg.draw.circle(s,"#ffebbb",(294,67),26)
        pg.draw.circle(s,"#fff6da",(297,64),22)
        for _ in range(22):
            x,y = rand(W),rand(38,124)
            if abs(x-294)<41 and y<82:
                continue
            c = s.get_at((x,y))
            for j in range(10):
                s.fill(c.lerp("#ffc393",.25), (x+rand(-30,22),y+rand(-6,6),rand(9,39),rand(1,4)))
            s.fill(c.lerp("#ffe8a0",.45), (x-15,y+7,rand(22,54),1))
        for x,y,w in [(259,79,27),(272,80,20),(308,86,30),(279,89,17)]:
            s.fill("#ffcb9e",(x,y,w,2))
        for x,h in [(210,76),(249,91),(287,115),(325,102),(402,83),(452,63)]:
            pg.draw.polygon(s,"#975f90",[(x-67,171),(x,h),(x+85,171)])
            pg.draw.polygon(s,"#bd7392",[(x,h),(x+8,h+31),(x+85,171)])
            pg.draw.polygon(s,"#ffbdac",[(x-19,h+26),(x,h),(x+23,h+16),
                                         (x+9,h+14),(x+4,h+10),(x,h+16),(x-4,h+10)])
        for layer,col in enumerate(["#704d80","#47396a"]):
            for x in range(0,W,3):
                y = int(125 + 21*layer + 11*sin(x*.036-3.8) + 6*sin(x*.108))
                h = rand(1,7)
                pg.draw.polygon(s,col,[(x-3,y+4),(x,y-h),(x+4,y+4)])
                s.fill(col,(x,y+3,3,SHORE-y))

    def _tower(self,x,y,r,h):
        s, rand = self.sky, self.rng.randrange
        s.fill("#2b2551",(x-r,y,2*r,141-y))
        s.fill("#594273",(x-r+1,y,r+2,141-y))
        s.fill("#ac6481",(x-r+1,y,3,141-y))
        for _ in range(16):
            s.fill("#785379",(rand(x-r,x),rand(y,142),2,1))
        for level in range(y+6,133,14):
            for dx in (-r+3,2):
                s.fill(INK,(x+dx-1,level,4,7))
                s.fill("#ffbb73",(x+dx,level,2,5))
                s.fill("#fff6b9",(x+dx,level+1,1,3))
            s.fill("#36264e",(x-r-1,level+10,2*r+2,2))
        pg.draw.polygon(s,"#261c49",[(x-r-4,y+2),(x,y-h),(x+r+4,y+2)])
        pg.draw.polygon(s,"#673664",[(x-r-4,y+2),(x,y-h),(x+1,y)])
        pg.draw.line(s,"#ea7e74",(x-r-4,y+1),(x,y-h))
        s.fill("#e5977b",(x-r-3,y,2*r+6,1))
        s.fill("#302243",(x,y-h-10,1,11))
        pg.draw.polygon(s,"#e54f5f",[(x,y-h-10),(x-11,y-h-8),(x,y-h-5)])
        s.fill("#ffbf74",(x,y-h-11,1,2))
        _halo(s,x,y+10,r+9,(89,38,8))

    def _castle(self):
        s,rand = self.sky,self.rng.randrange
        pg.draw.polygon(s,"#30284f",[(304,171),(330,134),(357,116),(409,117),(452,171)])
        for x in range(309,451,3):
            y = 120+int(abs(380-x)*.55)+rand(-7,7)
            s.fill(self.rng.choice(["#342c56","#4c3761","#2d274b"]),(x,y,4,SHORE-y))
        for tower in [(360,91,8,26),(393,83,9,31),(377,63,11,31),(349,110,7,20),(408,103,7,27)]:
            self._tower(*tower)
        for x,y in [(358,106),(385,97),(371,95)]:
            s.fill("#382755",(x,y,19,44))
            pg.draw.polygon(s,"#7b3f68",[(x-2,y+1),(x+9,y-11),(x+21,y+1)])
            s.fill("#da7b6e",(x,y,19,1))
            for i in (3,8,13):
                s.fill("#ffac64",(x+i,y+4,2,6))
        for x in range(341,417,4):
            s.fill("#221d44",(x,115,4,23))
            s.fill("#644264",(x,113,2,21))
            s.fill("#fca973",(x,113,2,1))
        for x in (340,366,392,417):
            self._tower(x,111,6,16)
        pg.draw.circle(s,INK,(379,127),7)
        s.fill(INK,(372,127,15,13))
        s.fill("#ffc57b",(375,127,9,10))
        pg.draw.circle(s,"#ffdfa4",(379,127),4)
        _halo(s,379,129,31,(145,61,12))
        for x in range(300,460,3):
            y = min(169,145+int(.19*abs(380-x)))+rand(-4,3)
            pg.draw.polygon(s,"#191e40",[(x-5,y+8),(x,y-rand(1,15)),(x+6,y+8)])
            s.fill("#191e40",(x,y+5,4,171-y))
        for x,y in [(339,156),(353,151),(366,155),(385,149),(396,159),(423,155),(453,159)]:
            s.fill("#392646",(x,y,11,9))
            pg.draw.polygon(s,INK,[(x-3,y+1),(x+5,y-6),(x+14,y+1)])
            for j in (2,7):
                s.fill("#ffbe62",(x+j,y+3,2,3))
            _halo(s,x+5,y+5,14,(124,55,10))

    def _lake(self):
        s = self.sky
        self.water = pg.Surface((W+12,H-SHORE))
        for j in range(H-SHORE):
            self.water.blit(s,(6,j),(0,SHORE-1-j,W,1))
            color = pg.Color("#644e8e").lerp("#152147",j/(H-SHORE))
            tint = pg.Surface((W+12,1))
            tint.fill(color)
            tint.set_alpha(90+j)
            self.water.blit(tint,(0,j))
        _halo(self.water,300,16,60,(104,60,22))
        rand = self.rng.randrange
        for _ in range(740):
            x,y = rand(203,W),rand(H-SHORE)
            color = self.water.get_at((x,y))
            color = color.lerp("#dbacc6" if rand(3) else INK,.18)
            self.water.fill(color,(x,y,rand(1,13),1))
        for _ in range(93):
            self.water.fill("#ffbb88",(rand(286,320),rand(0,58),rand(1,12),1))
        for x in (342,358,373,390,403,428,458):
            for _ in range(9):
                self.water.fill("#df8673",(x+rand(-3,3),rand(1,29),rand(1,6),1))

    def _pine(self, x, y, h):
        s = self.front
        s.fill(INK,(x-2,y-h,4,h))
        for j in range(10):
            w = round((j+2)*h*.023)
            b = y-h+j*h//12
            pg.draw.polygon(s,"#191935",[(x,b-8),(x-w,b+h//5),(x,b+h//7),(x+w,b+h//5)])
            for sign in (-1,1):
                pg.draw.line(s,"#342756",(x,b-8),(x+sign*w,b+h//5),2)

    def _headland(self):
        s,rand = self.front,self.rng.randrange
        for x,h in [(182,145),(231,78),(212,114),(438,54),(458,92),(477,115)]:
            self._pine(x,227,h)
        # A high grassy ledge opening toward the castle.
        for x in range(W):
            y = int(210+max(0,x-292)*1.3+3*sin(.078*x)+rand(-2,2))
            y = min(y, int(242+(429-x)*.35+rand(-2,2)))
            s.fill(INK,(x,y,1,H-y))
            s.fill("#35244a",(x,y,1,rand(5,17)))
            s.fill("#a34c67",(x,y,1,rand(1,5)))
            if rand(4)==0:
                pg.draw.line(s,"#572948",(x,y+2),(x-2,y-rand(3,10)))
        for _ in range(360):
            x,y = rand(W),rand(205,275)
            if 307<x<414 and y<255:
                continue
            pg.draw.circle(s,"#191634",(x,y+13),rand(2,7))
            if x<260 or x>286:
                s.fill(self.rng.choice(["#f37f70","#9b4d78","#ffcc81","#613457"]),(x,y,2,2))
        for x in range(0,235,14):
            pg.draw.circle(s,INK,(x,rand(-18,3)),rand(17,41))
        for _ in range(118):
            x,y = rand(416,499),rand(-10,57)
            if y>0.68*(x-410):
                continue
            pg.draw.circle(s,self.rng.choice([INK,"#201940","#272047"]),(x,y),rand(4,14))
            s.fill("#714064",(x-7,y+8,3,2))
        for _ in range(95):
            x,y = rand(135,225),rand(0,27)
            pg.draw.circle(s,"#13152d",(x,y),rand(2,10))
            s.fill("#4e3858",(x+4,y+9,3,1))

    def _shade(self):
        self.shade = pg.Surface((W,H),pg.SRCALPHA)
        for x in range(279):
            a = max(0,min(1,(279-x)/109))
            self.shade.fill((11,15,37,round(228*a*a*(3-2*a))),(x,0,1,H))

    def draw(self,canvas,t,density=1):
        s = self.frame
        s.blit(self.sky,(0,0))
        for i,(x,y) in enumerate(self.stars):
            if sin(t*2+i*3)>.81:
                s.fill("#fff1cf",(x-1,y,3,1))
                s.fill("#fff1cf",(x,y-2,1,5))
        for j in range(H-SHORE):
            d = sin(j*2.9+t*2)+sin(j*.7-t*1.5)
            s.blit(self.water,(0,SHORE+j),(6+round((1+j*.02)*d),j,W,1))
        s.blit(self.front,(0,0))
        # The red scarf ripples out from Pip's collar.
        for dx in range(4,43):
            y = int(184+sin(dx*.18-t*4)*dx*.1+dx*.17)
            s.fill("#a4234a",(275-dx,y,1,5))
            s.fill("#fa644d",(275-dx,y,1,2))
        s.blit(self.hero,(260,161))
        s.blit(self.shade,(0,0))
        for j in range(round(32*density)):
            x = round(212+j*89%257+6*cos(t*.7+j))
            y = round(145+j*43%117+8*sin(t*.9+j))
            if sin(t*2+j*.5)>0:
                _halo(s,x,y,6,(96,56,15))
                s.fill("#ffdc88",(x,y,1,1))
        if canvas is not None:
            hd.backdrop(canvas,s)

