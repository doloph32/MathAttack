"""Six hand-drawn pixel landscapes for the roads beyond Frostfall.

Each region paints one contiguous world for both the atlas and the camera.
Animated accents are restricted to the visible part of the field.
"""
from functools import lru_cache
from math import cos, sin, tau
from random import Random

import pygame as pg

WIDTH, HEIGHT, TILE = 1680, 920, 80

# Night sky, horizon, light, distance, shadow, depths, ripples, cliff, sod, walk, trim.
PALETTES = {
    3: ("#184258","#fddd9c","#ffeda6","#539474","#143841","#164855","#267272","#563d39","#598452","#a8ba59","#dcce73"),
    4: ("#2788b4","#ffe5b2","#fff3b0","#58b3bd","#143d5c","#1b8ca1","#2ac9c6","#b0664e","#d6965e","#f4c785","#fff3b7"),
    5: ("#b65668","#ffdc87","#ffe9a3","#cb7350","#63333f","#a44a38","#c5683e","#743345","#b95839","#efb15d","#ffdf92"),
    6: ("#210f29","#ff8249","#ffce5e","#863744","#28192c","#a8252c","#f95522","#341e30","#453447","#655064","#c18a68"),
    7: ("#131037","#885cc6","#ffe99c","#463875","#211e46","#241748","#493477","#201e3d","#574684","#8272b0","#b59fe0"),
    8: ("#539aca","#fff3ce","#fffbd0","#92aacb","#44416a","#5587b8","#8dbae0","#755774","#ce8b53","#eae1ca","#fff7d8"),
}


def _rect(s, color, x, y, w, h):
    s.fill(color, (x,y,w,h))


def _line(s, color, x,y, u,v, width=1):
    pg.draw.line(s, color, (x,y), (u,v), width)


def _oval(s, color, x, y, w, h):
    pg.draw.ellipse(s, color, (x-w//2,y-h//2,w,h))


def _gem(s, color, x, y, w, h):
    pg.draw.polygon(s, color, [(x-w,y),(x,y-h),(x+w,y),(x,y+h)])


@lru_cache(maxsize=32)
def _halo(color, radius):
    image = pg.Surface((2*radius, 2*radius))
    c = pg.Color(color)
    for r in range(radius, 0, -1):
        pg.draw.circle(image, c.lerp("black", 1-(1-r/radius)**2), (radius,radius), r)
    return image


def _shine(s, x, y, radius, color):
    s.blit(_halo(color,radius),(x-radius,y-radius),special_flags=pg.BLEND_RGB_ADD)


def _wheel(s, x, y, r, angle):
    for j in range(12):
        a = angle+j*tau/12
        u,v = round(x+r*cos(a)),round(y+r*sin(a))
        if j%2==0:
            _line(s,"#c18b5b",x,y,u,v,3)
        _rect(s,"#efba68",u-2,v-2,5,5)
    pg.draw.circle(s,"#f3be70",(x,y),r,4)
    pg.draw.circle(s,"#fff0b0",(x,y),r,1)
    pg.draw.circle(s,"#875466",(x,y),6)
    pg.draw.circle(s,"#ffe798",(x,y),3)


class RealmArt:
    def __init__(self, level, layout):
        self.level = level
        self.layout = layout
        self.rng = Random(131*level)
        self.world = pg.Surface((WIDTH, HEIGHT))
        (self.sky,self.horizon,self.light,self.far,self.ink,self.depth,self.tide,
         self.cliff,self.bank,self.path,self.trim) = PALETTES[level]
        self.lights = []
        self.wheels = []
        self.shimmer = []
        self._skyline()
        self._depths()
        self._platforms()
        self._scenery()
        self._crossings()

    def _tile(self,i,j):
        return self.layout[j][i] if 0<=i<19 and 0<=j<9 else "#"

    def _skyline(self):
        s,rand = self.world,self.rng.randrange
        for y in range(120):
            s.fill(pg.Color(self.sky).lerp(self.horizon,y/120),(0,y,WIDTH,1))
        if self.level in (6,7):
            for _ in range(800):
                s.fill(self.light,(rand(WIDTH),rand(95),1,1))
        else:
            for _ in range(69):
                x,y = rand(WIDTH),rand(4,78)
                color = s.get_at((x,y)).lerp(self.light,.32)
                for j in range(8):
                    _rect(s,color,x+rand(-33,39),y+rand(-4,4),rand(8,56),rand(1,4))
        for x in (262,1392):
            pg.draw.circle(s,self.light,(x,50),26)
            if self.level==7:
                pg.draw.circle(s,"#342154",(x+10,42),22)
            _shine(s,x,50,65,"#a26e29")
        for x in range(-80,WIDTH+120,56):
            y = rand(54,95)
            pg.draw.polygon(s,self.far,[(x-83,120),(x,y),(x+80,120)])
            pg.draw.polygon(s,pg.Color(self.far).lerp(self.ink,.16),[(x-13,120),(x,y),(x+80,120)])
        if self.level==3:
            for x in range(0,WIDTH,7):
                pg.draw.circle(s,"#3c755d",(x,106),rand(13,29))
            for x in range(0,WIDTH,122):
                self._tree(x,122,rand(53,84))
                if x%244==0:
                    self._arch(x+62,119)
        elif self.level==4:
            _rect(s,"#59cad2",0,97,WIDTH,23)
            for _ in range(420):
                _rect(s,"#98e3dc",rand(WIDTH),rand(98,120),rand(2,16),1)
            for x in range(60,WIDTH,277):
                _oval(s,"#297889",x,108,114,14)
                _oval(s,"#3a9278",x,102,80,20)
                self._palm(x-24,105,42)
                self._palm(x+8,101,63)
                _line(s,self.ink,x+108,68,x+108,104,2)
                pg.draw.polygon(s,"#fff0c9",[(x+110,69),(x+110,95),(x+130,95)])
                pg.draw.polygon(s,"#e6774e",[(x+106,75),(x+106,95),(x+91,95)])
                pg.draw.polygon(s,"#793f40",[(x+89,98),(x+133,98),(x+125,105),(x+97,105)])
        elif self.level==5:
            for x in range(0,WIDTH,170):
                top = rand(13,68)
                w = 120-top
                pg.draw.polygon(s,"#f3994c",[(x-w,120),(x,top),(x+w,120)])
                pg.draw.polygon(s,"#a14338",[(x+13,120),(x,top),(x+w,120)])
                pg.draw.polygon(s,"#ffdd7c",[(x-13,top+13),(x,top),(x+13,top+13)])
                for y in range(top+20,120,7):
                    _line(s,"#cf6533",x+top-y,y,x,y)
            for x in range(0,WIDTH,47):
                self._column(x,122,rand(20,62))
        elif self.level==6:
            for x in range(90,WIDTH,230):
                pg.draw.polygon(s,"#391e34",[(x-125,121),(x-18,44),(x+20,44),(x+99,121)])
                for j in range(5):
                    a = x+rand(-19,19)
                    _line(s,"#fa5925",a,43,a+rand(-51,40),120,rand(1,4))
                _line(s,"#ffba37",x-20,44,x+20,44,4)
                _shine(s,x,44,49,"#ec5a16")
            for x in range(16,WIDTH,42):
                self._stack(x,126,rand(28,79))
        else:
            for x in range(6,WIDTH,48):
                self._spire(x,125,rand(32,86),rand(10,18))
            if self.level==7:
                for x in range(142,WIDTH,321):
                    self.wheels.append((x,76,27))
                    pg.draw.circle(s,self.ink,(x,76),32)
                    pg.draw.circle(s,"#9974d1",(x,76),33,2)
            else:
                for x in range(0,WIDTH,206):
                    self._arch(x,121)
                    self._spire(x+43,124,77,13)
                    self._spire(x-43,124,77,13)

    def _depths(self):
        s,rand = self.world,self.rng.randrange
        s.fill(self.depth,(0,120,WIDTH,800))
        for _ in range(1800):
            x,y = rand(WIDTH),rand(122,HEIGHT)
            if self.level==8:
                _oval(s,"#82acdb",x,y,rand(38,95),rand(24,56))
                _oval(s,"#aecde7",x,y-9,rand(32,79),rand(16,42))
                _oval(s,"#d6e8f5",x,y-18,rand(28,68),rand(13,28))
            elif self.level==6:
                _oval(s,self.tide,x,y,rand(32,62),rand(8,22))
                _rect(s,"#ff922f",x,y-2,rand(8,23),3)
            elif self.level==5:
                _oval(s,self.tide,x,y,rand(50,120),rand(7,19))
                _line(s,"#e98943",x-11,y-3,x+11,y-4)
            else:
                _rect(s,self.tide,x,y,rand(10,63),rand(1,4))
        for _ in range(7100):
            x,y = rand(WIDTH),rand(121,HEIGHT)
            if self.level==7:
                s.fill(self.light,(x,y,1,1))
            else:
                _rect(s,s.get_at((x,y)).lerp(self.light,.24),x,y,rand(2,17),1)

    def _platforms(self):
        s,rand = self.world,self.rng.randrange
        # Lay all cliff faces first so adjacent walking tiles meet without seams.
        def land(i,j):
            return self._tile(i,j) not in "#+"
        points = [(i,j,80+80*i,120+80*j)
                  for j in range(9) for i in range(19) if land(i,j)]
        for i,j,x,y in points:
            if not land(i,j+1):
                _rect(s,self.ink,x,y+77,80,17)
                _rect(s,self.cliff,x,y+75,80,14)
                for a in range(x,x+78,6):
                    _rect(s,self.bank,a,y+80,rand(3,6),rand(2,8))
        t = pg.Color(self.path)
        border = t.lerp(self.bank,.38)
        for i,j,x,y in points:
            _rect(s,self.path,x,y,80,80)
            if self.level>=6:
                for a in range(x,x+80,20):
                    for b in range(y,y+80,16):
                        _line(s,border,a,b,a+18,b)
                        _line(s,border,a,b,a,b+14)
                        _line(s,t.lerp(self.trim,.48),a+1,b+1,a+18,b+1)
                        if self.level==6:
                            _rect(s,self.trim,a+3,b+3,2,2)
                        elif self.level==8 and rand(8)==1:
                            _gem(s,t.lerp(self.bank,.25),a+10,b+8,5,3)
            for _ in range(95 if self.level<6 else 23):
                a,b = rand(x,x+74),rand(y,y+78)
                c = t.lerp(self.trim if rand(2) else self.bank,rand(14,43)/100)
                _rect(s,c,a,b,rand(1,7),rand(1,3))
            # A gilded compass inset at crossroads, or a faint radial motif.
            if self.level>=6 and self._tile(i,j)=="." and rand(4)==0:
                for r in (13,16):
                    pg.draw.circle(s,border,(x+40,y+40),r,1)
                _gem(s,self.trim,x+40,y+40,5,12)
                _gem(s,self.trim,x+40,y+40,12,4)
            if self.level in (3,4,5):
                for _ in range(6):
                    a,b = rand(x+5,x+75),rand(y+5,y+75)
                    if self.level==3:
                        _line(s,self.bank,a,b,a-3,b-3)
                        _line(s,"#78943d",a,b,a+1,b-5)
                        if rand(4)==1:
                            pg.draw.circle(s,self.rng.choice(["#ffd28c","#fff6c3","#fc8f94"]),(a+1,b-5),2)
                    else:
                        _oval(s,border,a,b,rand(3,8),3)
                        _rect(s,self.trim,a-1,b-1,3,1)
            for di,dj in ((1,0),(-1,0),(0,1),(0,-1)):
                if self._tile(i+di,j+dj)!="#":
                    continue
                for k in range(0,80,4):
                    a = x+(0 if di==-1 else 79 if di==1 else k)
                    b = y+(0 if dj==-1 else 79 if dj==1 else k)
                    inset = rand(3,8) if self.level<6 else 5
                    for m in range(inset):
                        c = self.ink if m==0 else self.trim if m==1 else self.bank
                        _rect(s,c,a-di*m,b-dj*m,4 if dj else 1,4 if di else 1)
                    if self.level==3 and rand(3)==0:
                        pg.draw.circle(s,"#5d9043",(a,b-2),4)
                        _rect(s,"#c2d552",a-2,b-5,4,2)
                    if self.level>=6 and k%20==0:
                        _rect(s,self.trim,a-di*3,b-dj*3,3,3)

    def _tree(self,x,y,h):
        s,rand = self.world,self.rng.randrange
        pg.draw.polygon(s,"#412c34",[(x-12,y),(x-5,y-h),(x+3,y-h),(x+15,y)])
        _line(s,"#986040",x-6,y,x-2,y-h,4)
        for _ in range(29):
            a,b = x+rand(-20,21), y-h+rand(-4,15)
            _line(s,"#57343a",x,y-h//2,a,b,3)
        for _ in range(26):
            a,b = x+rand(-23,24), y-h+rand(-4,18)
            pg.draw.circle(s,"#153b35",(a,b+6),12)
            if rand(4)==1:
                _line(s,"#327448",a,b+7,a,b+rand(13,31),2)
        for _ in range(40):
            a,b = x+rand(-24,25), y-h+rand(-7,16)
            pg.draw.circle(s,"#2d6c42",(a,b+3),9)
            pg.draw.circle(s,"#4b963f",(a,b),7)
            _oval(s,"#9bc943",a-3,b-4,7,4)
            _rect(s,"#ebda61",a-4,b-5,3,1)

    def _column(self,x,y,h):
        s = self.world
        face,side,lit = {
            3:("#889575","#505b58","#cad68e"),
            5:("#cb7333","#823442","#ffc865")
        }.get(self.level,("#c9bbba","#795579","#ffeda9"))
        _rect(s,self.ink,x-8,y-h,16,h)
        _rect(s,face,x-7,y-h,14,h-1)
        _rect(s,side,x+3,y-h,4,h-1)
        _rect(s,lit,x-7,y-h,2,h-1)
        for b in (y-5,y-h,y-h+7):
            _rect(s,side,x-10,b,20,5)
            _rect(s,lit,x-10,b,20,2)
        _gem(s,self.ink,x,y-h+17,4,6)
        _gem(s,self.light,x,y-h+17,2,4)
        if self.level==5:
            pg.draw.polygon(s,"#703549",[(x-10,y-h),(x,y-h-13),(x+10,y-h)])
            pg.draw.polygon(s,"#ffce66",[(x-10,y-h),(x,y-h-13),(x,y-h)])
        elif self.level==3:
            _rect(s,"#658c38",x-11,y-h-3,22,4)
            _line(s,"#8cbe42",x-5,y-h,x-5,y-h+15,3)

    def _arch(self,x,y):
        s = self.world
        self._column(x-19,y,39)
        self._column(x+19,y,39)
        c = "#7e9667" if self.level==3 else "#ffe6aa"
        for i in range(17):
            a = i*tau/32
            u,v = x+round(19*cos(a)),y-39-round(19*sin(a))
            _rect(s,self.ink,u-5,v-4,11,11)
            _rect(s,c,u-5,v-5,10,8)
        _gem(s,self.ink,x,y-58,6,9)
        _gem(s,self.light,x,y-58,4,6)
        self.lights.append((x,y-58))

    def _palm(self,x,y,h):
        s = self.world
        for k in range(h):
            a = x+round(9*sin(3*k/h))
            _rect(s,"#673f40",a-4,y-k,7,1)
            _rect(s,"#de974f" if k%6 else "#8b503f",a-4,y-k,4,1)
        for side in (-1,1):
            for j in range(4):
                a,b = x,y-h
                for i in range(1,13):
                    u,v = x+side*round(i*(2.6-j*.48)),y-h+round(.26*i*i-(3+j*.9)*i)
                    _line(s,"#135a50",a,b+4,u,v+4,6)
                    _line(s,"#379655",a,b,u,v,5)
                    _line(s,"#acd951",a,b-2,u,v-2,2)
                    a,b = u,v
        for a in (-4,2,6):
            pg.draw.circle(s,"#733a2a",(x+a,y-h+4),4)

    def _stack(self,x,y,h):
        s = self.world
        _rect(s,self.ink,x-9,y-h,18,h)
        _rect(s,"#713544",x-7,y-h,5,h)
        for b in range(y-h,y-6,12):
            _rect(s,"#322136",x-11,b,22,5)
            _rect(s,"#d26537",x-11,b,22,1)
        _rect(s,"#ffa038",x-7,y-h,14,3)
        for i in range(7):
            pg.draw.circle(s,"#432234",(x+i*2,y-h-6-i*4),4+i)
        self.lights.append((x,y-h))

    def _spire(self,x,y,h,w):
        s = self.world
        wall,trim,roof = (("#514474","#cf996f","#3c265e") if self.level==7
                          else ("#e6cebd","#f7cd6e","#419cc6"))
        _rect(s,self.ink,x-w,y-h,2*w,h)
        _rect(s,wall,x-w+2,y-h,w+4,h-3)
        for b in range(y-h+8,y-4,14):
            for a in (-w//2,w//2):
                _rect(s,self.ink,x+a-3,b-1,6,9)
                _rect(s,self.light,x+a-2,b,4,7)
            _rect(s,trim,x-w,b+9,2*w,2)
        peak = y-h-2*w
        pg.draw.polygon(s,roof,[(x-w-5,y-h),(x,peak),(x+w+5,y-h)])
        _line(s,trim,x-w-5,y-h,x,peak,2)
        _rect(s,trim,x-w-5,y-h,2*w+10,3)
        _gem(s,self.light,x,peak,3,5)
        self.lights.append((x,peak))

    def _scenery(self):
        s,rand = self.world,self.rng.randrange
        for j in range(10):
            for i in range(-1,20):
                if self._tile(i,j)!="#":
                    continue
                x,y = 120+i*TILE,160+j*TILE
                for _ in range(10):
                    self.shimmer.append((x+rand(-36,37),y+rand(-32,33)))
                choice = rand(10)
                x += rand(-5,6)
                y += rand(-2,6)
                if j==9:
                    choice = 2
                if self.level==3:
                    if choice<7:
                        _oval(s,self.ink,x,y+24,68,22)
                        _oval(s,"#466933",x,y+19,62,17)
                        if choice<5:
                            self._tree(x,y+21,rand(38,54))
                        else:
                            self._arch(x,y+24)
                    else:
                        for _ in range(7):
                            a,b = x+rand(-25,25),y+rand(-24,25)
                            _oval(s,"#518b43",a,b,17,8)
                            _line(s,"#93c854",a-6,b-2,a+2,b-3)
                            if rand(2)==0:
                                _gem(s,"#ff91b1",a,b-3,5,5)
                                _gem(s,self.light,a,b-4,2,2)
                elif self.level==4:
                    if choice<4:
                        _oval(s,"#97fff2",x,y+24,77,27)
                        _oval(s,"#e79959",x,y+24,68,22)
                        _oval(s,"#ffdb91",x,y+19,64,20)
                        self._palm(x,y+22,rand(29,42))
                        for _ in range(8):
                            u,v = x+rand(-19,20),y+rand(14,26)
                            _oval(s,"#3a9374",u,v,8,6)
                            _rect(s,"#dbeb63",u-2,v-4,4,2)
                    else:
                        for _ in range(rand(1,4)):
                            a,b = x+rand(-24,25),y+rand(-24,25)
                            _oval(s,"#58e0cd",a,b+4,26,10)
                            _oval(s,"#284963",a,b,18,12)
                            _oval(s,"#73838c",a-1,b-3,16,9)
                            _oval(s,"#c2b497",a-3,b-5,10,5)
                            if rand(2)==0:
                                for dx in (-5,1,6):
                                    _line(s,"#fd8874",a,b,a+dx,b-rand(9,18),3)
                elif self.level==5:
                    for k in range(4 if choice<8 else 2):
                        w = 64-9*k
                        a,b = x+rand(-5,5),y+21-10*k
                        _oval(s,"#723143",a,b,w,24)
                        _oval(s,"#b4532f",a,b-4,w,24)
                        _oval(s,"#e48b40",a,b-8,w,22)
                        _oval(s,"#ffb555",a-4,b-10,w-14,13)
                        for _ in range(5):
                            u = rand(a-w//3,a+w//3)
                            _rect(s,"#863541",u,b+2,rand(1,5),5)
                    if choice<4:
                        self._column(x,y-7,30)
                    elif choice<8:
                        _line(s,"#456039",x,y-15,x,y-40,8)
                        for dx in (-9,10):
                            _line(s,"#546b35",x,y-21,x+dx,y-21,5)
                            _line(s,"#789339",x+dx,y-21,x+dx,y-30,5)
                        _oval(s,"#fa5142",x,y-40,8,6)
                elif self.level==6:
                    if choice<6:
                        _oval(s,self.ink,x,y+23,72,24)
                        _rect(s,self.ink,x-30,y+6,60,18)
                        _oval(s,"#785064",x,y+6,62,22)
                        if choice<3:
                            self._stack(x-14,y+7,32)
                            self._stack(x+11,y+6,19)
                        else:
                            self.wheels.append((x,y-10,22))
                    else:
                        _shine(s,x,y,48,"#9f3a0c")
                        for _ in range(4):
                            a,b = x+rand(-25,25),y+rand(-25,25)
                            _oval(s,self.ink,a,b,22,9)
                            _oval(s,"#693542",a-2,b-3,17,6)
                elif self.level==7:
                    if choice<6:
                        _oval(s,"#0f1333",x,y+28,65,18)
                        self._spire(x,y+27,40,15)
                        self.wheels.append((x,y+1,13))
                    else:
                        gears = [(0,0,23)] if choice==6 else [(-9,-10,19),(16,14,11)]
                        for dx,dy,r in gears:
                            pg.draw.circle(s,"#131033",(x+dx,y+dy),r+5)
                            self.wheels.append((x+dx,y+dy,r))
                else:
                    if choice<6:
                        pg.draw.polygon(s,"#7370a2",[(x-29,y+11),(x+31,y+10),(x+4,y+39)])
                        _oval(s,"#8a5c78",x,y+14,70,22)
                        _oval(s,"#f9eab7",x,y+10,68,21)
                        if choice<3:
                            self._arch(x,y+14)
                        else:
                            self._spire(x,y+12,32,12)
                    else:
                        for a in (-18,0,16):
                            _oval(s,"#dceffc",x+a,y,46,30)
                            _oval(s,"#fff8dd",x+a,y-6,36,27)

    def _crossings(self):
        s = self.world
        for j,row in enumerate(self.layout):
            for i,tile in enumerate(row):
                if tile!="+":
                    continue
                x,y = 80+80*i,120+80*j
                sides = [(a,b) for a,b in [(0,-1),(0,1),(-1,0),(1,0)]
                         if self._tile(i+a,j+b)=="#"]
                vertical = sum(abs(a) for a,b in sides)>sum(abs(b) for a,b in sides)
                planks = pg.Surface((80,80))
                planks.fill(self.ink)
                color = "#b67146" if self.level<6 else self.path
                for a in range(0,80,8):
                    _rect(planks,color,a,4,7,72)
                    _rect(planks,self.trim,a,4,1,72)
                    for b in (9,69):
                        _rect(planks,self.ink,a+2,b,2,2)
                s.blit(pg.transform.rotate(planks,90) if vertical else planks,(x,y))
                # Rails only face blocked ground so corner bridges stay visually open.
                for di,dj in sides:
                    a = x+(2 if di==-1 else 76 if di==1 else 0)
                    b = y+(2 if dj==-1 else 76 if dj==1 else 0)
                    _rect(s,self.trim,a,b,80 if dj else 2,80 if di else 2)
                    for offset in (8,40,72):
                        u,v = a+offset*abs(dj),b+offset*abs(di)
                        _rect(s,self.ink,u-3,v-3,7,7)
                        _rect(s,self.light,u-1,v-1,3,3)

    def draw(self,s,camera,t,won):
        left,top = camera
        s.blit(self.world,(0,0),(left,top,480,270))
        for x,y,r in self.wheels:
            if -40 < x-left < 520 and -40 < y-top < 310:
                _wheel(s,x-left,y-top,r,t*(.31 if r>15 else -.52))
        for x,y in self.lights:
            if -30 < x-left < 510 and -30 < y-top < 300:
                _shine(s,x-left,y-top,20+round(3*sin(2*t+x)),"#d67820")
        for x,y in self.shimmer:
            if left<x<left+480 and top<y<top+270:
                v = sin(2*t+2*x+y)
                if v>.42:
                    w = round((v-.3)*10) if self.level in (3,4,6) else 2
                    _rect(s,self.light if not won else "#fff8c9",x-left+round(3*cos(t+y)),y-top,w,1)

