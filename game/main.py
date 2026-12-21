"""Briarbell and the Eight Realms. Run with Python and pygame-ce."""
import asyncio
from functools import lru_cache
import math
import random
import time
import pygame as pg
import chapter_ui as ui
import checkpoint
import realms
import preferences
import hd
import responsive
import compact_title
import compact_field
import compact_maps
import compact_encounters
from title_menu import Title
from chimes import Chimes, phrase
import battle_art
from travel import Travel
from walking import WalkCycle
from frostfall import Frostfall
from patrol import Patrol, FOES, figure

W, H = 480, 270
WORLD = 1160
BELLS = [(65, 213), (406, 160), (775, 215)]
KEEPER = (230, 176)
DARK = "#241e36"


def box(s, color, x, y, w, h):
    pg.draw.rect(s, color, (x, y, w, h))


def dot(s, color, x, y, radius):
    pg.draw.circle(s, color, (int(x), int(y)), radius)


@lru_cache(maxsize=8)
def _light(radius):
    light = pg.Surface((radius*2, radius*2))
    for i in range(radius, 0, -1):
        v = int(95*(1-i/radius)**2)
        dot(light, (v, v*0.65, v*0.22), radius, radius, i)
    return light


def glow(s, x, y, radius):
    s.blit(_light(radius), (x-radius, y-radius), special_flags=pg.BLEND_RGB_ADD)


def landscape():
    rng = random.Random(82)
    rand = rng.randrange
    s = pg.Surface((WORLD, H))
    for y in range(132):
        box(s, pg.Color("#8376aa").lerp("#ffcd94", min(1, y/90)), 0, y, WORLD, 1)
    for _ in range(90):
        box(s, "#f8b5a1", rand(WORLD), rand(28, 87), rand(8, 56), 2)
    dot(s, "#fff2be", 312, 65, 23)
    glow(s, 312, 65, 63)
    for x in range(0, WORLD, 32):
        pg.draw.polygon(s, "#a17993", [(x-75, 125), (x, rand(57, 100)), (x+75, 125)])
    for x in (155, 630):
        for off, h in [(-35, 62), (30, 56), (0, 39), (-14, 71), (15, 74)]:
            a = x+off
            box(s, "#735e83", a-9, h, 19, 80)
            box(s, "#ae8194", a-9, h, 6, 80)
            pg.draw.polygon(s, "#564b73", [(a-13,h),(a,h-24),(a+13,h)])
            box(s, "#584768", a, h-33, 1, 13)
            box(s, "#ce5361", a+1, h-33, 12, 5)
            for y in range(h+5, 112, 13):
                box(s, "#ffcd88", a, y, 3, 6)
    for x in range(0, WORLD, 5):
        dot(s, "#46516a", x, 118, rand(14, 31))
    sky = pg.transform.gaussian_blur(s, 1)
    s = pg.Surface((WORLD,H),pg.SRCALPHA)
    box(s, "#537762", 0, 123, WORLD, 150)
    for x in range(WORLD):
        y = 187 + int(13*math.sin(x/53))
        box(s, "#839054", x, 147+rand(6), 1, 94)
        box(s, "#b38358", x, y-19+rand(7), 1, 40)
        box(s, "#dfa569", x, y-14+rand(5), 1, 28)
    for _ in range(5500):
        x, y = rand(WORLD), rand(127, H)
        color = s.get_at((x,y)).lerp(rng.choice(["#fff59c", DARK]), .23)
        box(s, color, x, y, rand(1,6), 2)
        if abs(y-187-13*math.sin(x/53)) > 24 and rand(9)==0:
            box(s, "#3e6546", x,y,1,5)
            dot(s, rng.choice(["#ffcf70","#fff1cb","#ff9890"]), x,y,2)
    for x in (34, 87, 338, 491, 550, 791, 830, 884, 1090, 1140):
        box(s, "#533848", x-6, 85, 12, 60)
        box(s,"#925144",x-6,94,3,49)
        pg.draw.ellipse(s,(44,54,61),(x-26,139,62,7))
        for _ in range(75):
            a,b = x+rand(-35,36), rand(55,111)
            dot(s,"#21394a",a,b,14)
        for _ in range(175):
            a,b = rand(-43,44),rand(-39,38)
            if a*a+b*b>1640:
                continue
            c = ["#a3ad54","#718d45","#457353","#2c5651","#244650"][max(0,min(4,(b+a//3+rand(-9,10)+46)//18))]
            dot(s,c,x+a,80+b,rand(4,10))
            for j in range(7):
                box(s,c,x+a+rand(-10,11),80+b+rand(-9,10),4,3)
        for _ in range(95):
            a,b = rand(-40,40),rand(-40,23)
            if a*a+b*b<1650:
                box(s,rand(3) and "#899e52" or "#d3bb59",x+a,80+b,3,2)

    for x in (232, 702, 991):
        box(s, DARK, x-42, 93, 84, 50)
        box(s, "#edb477", x-39, 98, 78, 39)
        box(s, "#734046", x+17, 51, 12, 35)
        for i in range(46):
            a = x-6-i
            box(s, ["#ff9862","#c55045","#b54246","#89394a","#683447"][i%5], a,58+i,12+i*2,1)
        for row in range(9):
            for dx in range(-48+row%2*4,48,8):
                if abs(dx)+4<6+row*5:
                    box(s,rng.choice(["#a33e42","#c45544","#db6344"]),x+dx-3,58+row*5,7,4)
        box(s,"#ffbb70",x-6,58,13,2)
        box(s,"#472437",x-43,103,86,4)
        for off in (-36,-11,8,33):
            box(s, "#643848", x+off,104,4,35)
        box(s, "#583544", x-9,111,18,30)
        dot(s, "#ffbc54", x+4,127,2)
        for a in (x-24,x+23):
            box(s,DARK,a-8,110,16,18)
            for dx in (-6,1):
                box(s,"#ffdc76",a+dx,112,5,13)
            glow(s,a,119,32)
    for x in range(0,WORLD,6):
        y = rand(249,277)
        dot(s,"#304b49",x,y,14)
        dot(s,DARK,x,y+9,14)
    return sky, s


BUNNY = [
"  ##   ##  ",
" #ww# #ww# ",
" #ws# #sw# ",
" #ws###sw# ",
" #wwwwwww# ",
"#wwwwwwwww#",
"#ww#www#ww#",
"#wswwRwwsw#",
" #wwwwwww# ",
"  #ggggg#  ",
" #wbgggbw# ",
" #wbbgbbw# ",
"  #bbbbb#  ",
"  ##   ##  "]
PALETTE = dict(w="#fff5dd",a="#94aec9",g="#ffca55",s="#f58c82",
               p="#ffd3a5",r="#f55150",R="#a72b50",b="#407690")
PALETTE["#"] = DARK


PALETTE.update(o="#ed914a", t="#8f433c", l="#74d5a2", v="#9764ca")
CAT = [" #     #   ","#o#####o#  ","#ooooooo# #","#o#owo#o##o#","#wwwRwww#o#"," #owwwoo## ","  ##  ##   "]
FOX = [" #       # ","#o#     #o#","#os#####so#","#ooooooooo#","#oo#ooo#oo#","#wwwwRwwww#"," #wwwwwww# ","  #lllll#  "," #olwgwlo# "," #olllllo# ","  #ttttt#  ","  ##   ##  "]
MAGE = ["      ##    ","     #vv#   ","    #vvv##  ","   #vvvgv#  ","  #vvvvvv#  "," ##gggggg## ","#vvvvvvvvvv#"," ##pppppp## "," #w#ppp#w#  "," #wwpppww#  ","  #wwwww#   "," #vvvgvvv#  "," #pvvvvvp#  ","#vvvvvvvvv# "," ##ggggg##  ","  ##   ##   "]
BAKER = ["  ### ###  "," #www#www# ","#wwwwwwwww#"," #aaaaaaa# "," #ttttttt# "," #p#ppp#p# "," #pspppsp# ","  #ppppp#  "," #rwwwwwr# "," #pwwgwwp# "," #rwwwwwr# ","  ##   ##  "]
PEOPLE = [
    ("Clover", KEEPER, BUNNY, "The silent bell", "Gather three golden bells for the coronation.", "Hear that? The royal bell sings again!"),
    ("Fern", (431,208), FOX, "A crown of roses", "Pick three pink roses for the little queen.", "A perfect crown! Keep this blossom, Pip."),
    ("Bram", (686,168), BAKER, "The runaway loaf", "My cat Crumb ran west. Bring him back!", "Crumb! You smell of butter and adventure."),
    ("Orin", (952,202), MAGE, "Light the road", "Press {E} beside each of the three dark lanterns.", "The road is safe for the royal procession.")
]
ROSES = [(128,158),(594,222),(1040,159)]
LAMPS = [(315,224),(621,158),(1092,212)]
GROUPS = [BELLS, ROSES, [(355,163)], LAMPS]
V = pg.Vector2


class Adventure:
    def __init__(self):
        self.prefs = preferences.Preferences()
        self.pos = V(154,190)
        self.cat = V(GROUPS[2][0])
        self.items = set()
        self.done = set()
        self.travel = Travel()
        self.frost = Frostfall()
        self.realms = {level:realms.Realm(level) for level in range(3,9)}
        self.chimes = Chimes()
        self.patrol = Patrol()
        self.focus = 0
        self.say("Clover   /   Pip! Help us prepare for the queen's coronation.")

    @property
    def region(self):
        return self.realms[self.patrol.level] if self.patrol.level>2 else self.frost

    @property
    def field(self):
        return self.travel if self.patrol.level==1 else self.region

    def say(self, message):
        self.message_template = message
        self.message, self.timer = message.format_map(self.prefs.keys), 4

    def missing(self, i):
        return [p for p in GROUPS[i] if p not in self.items]

    def nearby(self):
        foe = self.patrol.nearest(self.pos)
        if foe is not None:
            return FOES[foe][0],5,"Battle"
        options = [(p, i, name) for i,(name,p,*_) in enumerate(PEOPLE)]
        options += [(p, 4, "Light lantern") for p in self.missing(3)]
        p,i,name = min(options, key=lambda a:self.pos.distance_to(a[0]))
        if self.pos.distance_to(p)<32:
            return p,i,name

    def interact(self):
        target = self.nearby()
        if not target:
            return
        p,i,name = target
        if i == 5:
            self.patrol.start(self.patrol.nearest(self.pos),self)
            return
        if i == 4:
            self.items.add(p)
            self.focus = 3
            self.say("A little light against the night.")
        elif i in self.done:
            self.say(name+"   /   "+PEOPLE[i][5])
        elif self.missing(i):
            self.focus = i
            self.say(name+"   /   "+PEOPLE[i][4])
        else:
            self.done.add(i)
            self.travel.coins += 15
            self.focus = next((j for j in range(4) if j not in self.done),0)
            self.say(name+"   /   "+PEOPLE[i][5]+"     +15 crowns")
            if len(self.done)==4:
                self.say("Level 1 complete! +15 crowns. Press {L} to travel to Level 2, Frostfall Pass.")

    def update(self, d, dt):
        self.timer -= dt
        if d:
            self.pos += d.normalize()*dt*self.travel.speed()*(115 if 3 in self.done else 96)
        self.pos.x = max(34,min(WORLD-34,self.pos.x))
        self.pos.y = max(153,min(226,self.pos.y))
        for i,group in enumerate(GROUPS[:3]):
            for p in group:
                if p not in self.items and self.pos.distance_to(p)<17:
                    self.items.add(p)
                    self.say(["A golden bell!","A velvet rose!","Crumb is following you!"][i])
        if not self.missing(2):
            dest = V(715,173) if 2 in self.done else self.pos
            self.cat.move_towards_ip(dest,min(135*dt,max(0,self.cat.distance_to(dest)-19)))


def stamp(rows):
    s = pg.Surface((12,len(rows)),pg.SRCALPHA)
    for j,row in enumerate(rows):
        for i,c in enumerate(row):
            if c!=" ":
                s.set_at((i,j),PALETTE[c])
    return s


class Village:
    def __init__(self):
        self.sky,self.land = landscape()
        self.frame = pg.Surface((W,H))
        # Only the skyline needs transparency. Convert the road once so
        # scanline scaling writes directly into the browser's RGB surface.
        self.road = self.land.subsurface(0,145,WORLD,H-145).convert(self.frame)
        self.cam = None
        self.terrain = pg.Surface((W,H))
        # Only the source offset changes as the camera pans.
        self.rows = [(round(W/(1+y*.0026)),self.terrain.subsurface(0,145+y,W,1))
                     for y in range(H-145)]
        self.sprites = {id(CAT):stamp(CAT)}
        for i,(_,_,rows,*_) in enumerate(PEOPLE):
            self.sprites[id(rows)] = figure(i)
        self.shade = pg.Surface((W,H))
        self.shadow = pg.Surface((34,9),pg.SRCALPHA)
        pg.draw.ellipse(self.shadow,(26,13,43,110),self.shadow.get_rect())
        self.front = pg.Surface((WORLD+240,40),pg.SRCALPHA)
        rng = random.Random(21)
        for x in range(0,WORLD+240,4):
            y = rng.randrange(21,44)
            for dy,color in enumerate(("#537163","#284453","#192538")):
                dot(self.front,color,x,y+dy*5,13)
            if x%12==0:
                dot(self.front,"#ffaf79",x,y-12,3)
        self.front = pg.transform.gaussian_blur(self.front,2)

    def project(self,p):
        z = 1+(p[1]-145)*.0026
        return round(240+(p[0]-self.cam)*z),round(p[1]),z

    def draw_terrain(self):
        s = self.terrain
        s.blit(self.sky,(-int((self.cam-242)*.42),0))
        s.blit(self.land,(240-round(self.cam),0),(0,0,WORLD,145))
        # Each scanline samples a narrower strip towards the viewer.
        for y,(width,row) in enumerate(self.rows):
            strip = self.road.subsurface(round(self.cam-width/2),y,width,1)
            pg.transform.scale(strip,(W,1),row)

    def draw(self,q,t,actor):
        cam = max(242,min(WORLD-242,q.pos.x))
        if cam != self.cam:
            self.cam = cam
            self.draw_terrain()
        s = self.frame
        s.blit(self.terrain,(0,0))
        night = .5-.5*math.cos(t*.088)
        self.shade.fill((255-119*night,244-94*night,235-28*night))
        s.blit(self.shade,(0,0),special_flags=pg.BLEND_RGB_MULT)
        for a in (232,702,991):
            for dx in (-24,23):
                glow(s,a+dx+240-round(self.cam),119,37)
            for j in range(5):
                f = (t*.35+j*.2)%1
                dot(s,"#eed1b8",a+263-self.cam+f*15,51-f*35,4-f*4)
        objects = [(p,i,rows) for i,(_,p,rows,*_) in enumerate(PEOPLE)]
        objects += [(q.pos,5,None),(q.cat,6,CAT)]
        for i in (0,1,3):
            objects.extend((p,i,None) for p in GROUPS[i] if i==3 or p not in q.items)
        objects.extend((foe[0],7+j,None) for j,foe in enumerate(FOES) if j not in q.patrol.defeated)
        for p,i,rows in sorted(objects,key=lambda a:a[0][1]):
            x,y,z = self.project(p)
            if not -40<x<W+40:
                continue
            s.blit(self.shadow,(x-16,y-5))
            if i>=7:
                img = pg.transform.scale_by(q.patrol.images[i-7],z*(1.4 if i==10 else 1))
                s.blit(img,img.get_rect(midbottom=(x,y-3-int(math.sin(t*4)*3))))
                box(s,"#ff7771",x-1,y-img.get_height()-17,3,6)
                box(s,"#ff7771",x-1,y-img.get_height()-9,3,2)
            elif i==5:
                glow(s,x,y-14,38)
                pin = actor.draw(s,x,y,.91*z)
                if 1 in q.done:
                    dot(s,"#ff6598",*pin,4)
                    dot(s,"#fff186",*pin,2)
            elif rows:
                bob = int(math.sin(t*3+i))
                img = self.sprites[id(rows)]
                img = pg.transform.scale_by(img,(2.24 if i==6 else .91)*z)
                top = y-img.get_height()-bob
                s.blit(img,(x-img.get_width()//2,top))
                if i<4 and i not in q.done:
                    h = top-9+int(2*math.sin(t*4))
                    pg.draw.polygon(s,"#ffdf70" if q.missing(i) else "#74ffcf",[(x,h-5),(x+4,h),(x,h+5),(x-4,h)])
            elif i==3:
                box(s,DARK,x-2,y-30,5,30)
                box(s,DARK,x-7,y-42,15,17)
                box(s,"#ffdb76" if p in q.items else "#747592",x-5,y-40,11,12)
                pg.draw.polygon(s,DARK,[(x-10,y-42),(x,y-50),(x+10,y-42)])
                if p in q.items:
                    glow(s,x,y-34,58)
            else:
                y -= int(3*math.sin(t*4+p[0]))
                glow(s,x,y-10,26)
                if i==0:
                    dot(s,DARK,x,y-10,8)
                    dot(s,"#ffbd24",x,y-10,6)
                    box(s,"#ffed88",x-8,y-7,16,4)
                    dot(s,"#ffffff",x-2,y-12,2)
                    dot(s,"#a75b28",x,y-2,2)
                else:
                    box(s,"#275347",x-1,y-12,3,14)
                    for dx,dy in ((0,-5),(5,0),(-5,0),(0,5)):
                        dot(s,"#ff669a",x+dx,y-14+dy,5)
                    dot(s,"#ffec92",x,y-14,4)
        for j in range(round(q.prefs.density*(48 if len(q.done)<4 else 145))):
            x,y = int((j*139+t*11-self.cam)%W),int((j*57-t*13+7*math.sin(j+t))%H)
            dot(s,"#fff2ae",x,y,1+j%2)
            if j%3==0:
                glow(s,x,y,9)
        s.blit(self.front,(-int((self.cam-240)*1.18),230))
        return s


class Game:
    """Own the field and its modal screens; only one receives input at a time."""

    def __init__(self, path=None, prefs=None, adventure=None):
        self.path = path
        self.prefs = prefs or preferences.Preferences()
        self.q = adventure or Adventure()
        self.q.prefs = self.prefs
        self.chimes = self.q.chimes
        self.prefs.apply_sound(self.chimes)
        self.atlas = None
        self.atlas_columns = 4
        self.buttons = []
        self.hover = None
        self.village = Village()
        self.journal = False
        self.walk = WalkCycle()
        self.ending = self.confirm = None
        self.t = 0
        self.running = True
        self.error = None
        self.auto = True
        if adventure is None and checkpoint.exists(path):
            self.restore()

    def save(self, manual=False):
        if not self.auto and not manual:
            return
        self.error = checkpoint.save(self.q,self.path)
        if self.error:
            self.q.say(self.error)
        else:
            self.auto = True
            if manual:
                self.q.say("Progress saved. F9 restores this checkpoint.")

    def restore(self):
        loaded, err = checkpoint.load(Adventure,self.path)
        if err:
            self.q.say(err)
            # Don't overwrite an unreadable file just because the player exited.
            if checkpoint.exists(self.path):
                self.auto = False
                self.error = "Checkpoint unavailable. Use F5 to create a fresh save."
            return
        self.q = loaded
        self.q.chimes = self.chimes
        self.q.prefs = self.prefs
        self.walk = WalkCycle()
        self.auto = True
        self.error = None
        self.welcome()

    def welcome(self):
        self.q.say("Welcome back, Pip!   {J}    "+("Map" if self.q.patrol.level>1 else "Journal")+"       F5    Save")

    def finish(self, n):
        self.ending = n
        self.chimes.play(62,66,69,74,76,81 if n==2 else 78)
        self.save()

    @property
    def paused(self):
        q = self.q
        return (self.atlas or self.confirm or self.ending or self.journal or q.travel.menu or
                q.region.lock is not None or q.patrol.page or q.patrol.enemy is not None)

    def pointer(self, position, click):
        """Use the same action handlers as keyboard input, on the visible screen only."""
        self.hover = position
        for rect,action in self.buttons:
            if not rect.collidepoint(position):
                continue
            if isinstance(action,tuple):
                kind,index = action
                if kind=="realm":
                    self.atlas = index
                    action = "Enter"
                elif kind=="item":
                    if click:
                        self.q.travel.cursor = index
                        self.q.travel.note = ""
                        self.buttons.clear()
                    return
                elif click and kind=="focus":
                    self.q.focus = index
                    return
                elif click and kind=="track":
                    self.q.region.tracked = index
                    return
                else:
                    return
            if click:
                code = {"Enter":pg.K_RETURN, "Esc":pg.K_ESCAPE}.get(action)
                if code is None:
                    code = pg.key.key_code(action.lower())
                self.key(pg.event.Event(pg.KEYDOWN,key=code,unicode=action if len(action)==1 else ""))
            return

    def key(self, e):
        self.buttons.clear()
        self.hover = None
        q = self.q
        p, f, tr = q.patrol, q.region, q.travel
        e = self.prefs.translate(e)
        k = e.key
        if k == pg.K_F2:
            self.chimes.enabled = not self.chimes.enabled
            self.prefs.values["chimes"] = self.chimes.enabled
            self.prefs.save()
            self.chimes.play(69,74)
            q.say(self.prefs.error or ("Chimes on" if self.chimes.enabled else "Chimes off"))
            return
        if self.atlas:
            if k in (pg.K_ESCAPE,pg.K_F1):
                self.atlas = None
            elif k in (pg.K_DOWN,pg.K_UP,pg.K_LEFT,pg.K_RIGHT):
                step = {pg.K_DOWN:self.atlas_columns,pg.K_UP:-self.atlas_columns,pg.K_LEFT:-1,pg.K_RIGHT:1}[k]
                self.atlas = (self.atlas-1+step)%8+1
            elif k in (pg.K_RETURN,pg.K_KP_ENTER,pg.K_SPACE,pg.K_l):
                if self.atlas<=realms.unlocked(q):
                    realms.enter(q,self.atlas)
                    self.atlas = None
                    self.chimes.play(67,74)
                    self.save()
            return
        if self.confirm:
            if k in (pg.K_RETURN,pg.K_KP_ENTER):
                if self.confirm == "restart":
                    fresh = Adventure()
                    error = checkpoint.save(fresh,self.path)
                    if error:
                        q.say(error)
                    else:
                        self.q = fresh
                        self.q.chimes = self.chimes
                        self.q.prefs = self.prefs
                        self.auto = True
                        self.error = None
                        self.walk = WalkCycle()
                        self.t = 0
                else:
                    self.restore()
                self.confirm = None
            elif k == pg.K_ESCAPE:
                self.confirm = None
            return
        if self.ending:
            if k in (pg.K_l,pg.K_RETURN,pg.K_KP_ENTER,pg.K_ESCAPE,pg.K_SPACE):
                self.ending = None
                q.timer = 0
                if k == pg.K_l:
                    realms.enter(q, p.level+1 if p.level<8 else 1)
                    self.save()
            return
        if tr.menu:
            tr.key(e)
            return
        if f.lock is not None:
            count = len(f.lit)
            f.answer(e,q)
            if len(f.lit) > count:
                self.chimes.play(62,69,74,74+2*count)
                self.save()
            return
        if p.enemy is not None or p.page:
            victories = len(p.defeated)
            p.key(e,q)
            if len(p.defeated)>victories:
                if p.level>=2 and 3 in p.defeated:
                    self.finish(p.level)
                else:
                    self.chimes.play(67,71,74)
                    self.save()
            return
        if k==pg.K_F1:
            self.journal = False
            self.atlas = p.level
        elif k in (pg.K_F5,pg.K_F9):
            self.journal = False
            if k == pg.K_F5:
                self.save(manual=True)
            elif checkpoint.exists(self.path):
                self.confirm = "load"
            else:
                q.say("No checkpoint yet. Press F5 to save.")
        elif k == pg.K_j or (self.journal and k == pg.K_ESCAPE):
            self.journal = not self.journal
        elif k==pg.K_TAB and p.level>=3:
            f.track_next()
        elif k == pg.K_TAB and p.level==1:
            q.focus = (q.focus+1)%len(PEOPLE)
        elif self.journal:
            if k == pg.K_r:
                self.journal = False
                self.confirm = "restart"
        elif k == pg.K_ESCAPE:
            self.running = False
        elif k == pg.K_l:
            if len(q.done)==4:
                realms.enter(q,realms.unlocked(q) if p.level==1 else 1)
                self.save()
            else:
                q.say("Finish all four coronation quests to unlock Frostfall. F1 shows all realms.")
        elif k == pg.K_i:
            tr.open("Inventory")
        elif k == pg.K_m:
            p.page = "tasks"
            p.note = "Each completed task earns +4 maximum HP."
        elif k in (pg.K_e,pg.K_SPACE):
            count = len(q.done)
            before = tr.coins
            q.field.interact(q)
            if p.level>=3 and before!=tr.coins:
                self.chimes.play(69,76)
                self.save()
            if len(q.done)>count:
                if len(q.done)==4:
                    self.finish(1)
                else:
                    self.chimes.play(66,69,74)
                    self.save()

    def update(self, d, dt):
        if self.paused:
            return
        q = self.q
        field = q.field
        # A room has its own coordinates. Read pos again after the update:
        # the tile realms replace the vector when a step succeeds.
        owner = q if field is q.travel and not q.travel.place else field
        start = owner.pos.copy()
        found = len(q.items)
        field.update(q,d,dt)
        delta = owner.pos-start
        foot = self.walk.advance(delta,dt)
        if foot:
            self.chimes.step(foot)
            if field is q.frost:
                field.footprint(delta,foot)
        if len(q.items)>found:
            self.chimes.play(76,81)
        self.t += dt

    def draw(self, canvas, moving, panel=None, stick=None):
        q, t = self.q, self.t
        p, f, tr = q.patrol, q.region, q.travel
        moving = moving and not self.paused

        self.buttons.clear()
        self.atlas_columns = 2 if panel and panel.tall else 4
        # These desktop views cover every pixel of the field.
        if not panel and self.atlas:
            ui.atlas(canvas,q,self.atlas,self.buttons)
            self.highlight(canvas)
            return
        if not panel and not self.ending and not self.confirm and p.enemy is not None and p.page!="tasks":
            p.overlay(canvas,self.buttons)
            self.highlight(canvas)
            return
        actor = self.walk.pose(paused=not moving)
        field = f.draw(q,t,actor) if p.level>1 else tr.draw(q,self.village,t,actor)
        if panel:
            panel.buttons = self.buttons
            if not self.paused:
                compact_field.draw(panel,self,field,stick,PEOPLE,FOES)
            else:
                compact_field.draw_world(panel,self,field,canvas.get_rect())
                ui.veil(canvas)
                if self.atlas or self.ending or self.confirm or self.journal:
                    compact_maps.draw(panel,self,PEOPLE,GROUPS)
                else:
                    compact_encounters.draw(panel,self)
            self.highlight(canvas)
            return
        hd.backdrop(canvas,field,self.prefs.scale)
        if self.ending:
            ui.ending(canvas,self.ending,pg.time.get_ticks()/1000,self.error,self.prefs.keys["L"],self.buttons)
        elif self.confirm:
            ui.confirmation(canvas,self.confirm,self.buttons)
        elif p.enemy is not None or p.page:
            p.overlay(canvas,self.buttons)
        elif tr.menu:
            ui.veil(canvas)
            tr.draw_menu(canvas,q,self.buttons)
        elif f.lock is not None:
            ui.lock_card(canvas,q,self.buttons)
        elif self.journal:
            ui.journal(canvas,q,PEOPLE,GROUPS,self.buttons)
        else:
            ui.field_hud(canvas,q,PEOPLE,FOES,self.buttons)
        self.highlight(canvas)

    def highlight(self,canvas):
        if self.hover:
            for rect,_ in self.buttons:
                if rect.collidepoint(self.hover):
                    pg.draw.rect(canvas,ui.GOLD,rect.inflate(2,2),2,7)
                    break


class Application:
    """The title owns no active adventure. Merely opening it never writes a save."""
    def __init__(self,path=None,settings_path=None):
        self.path = path
        self.prefs = preferences.Preferences(settings_path)
        self.prefs.load()
        self.touch = preferences.mobile_display()
        self.stick = responsive.Stick()
        self.drag_source = self.slider = None
        self.panel = self.canvas = None
        self.game = None
        self.running = True
        # WebAssembly can select a different pixel format when SDL opens
        # the display. Create all cached artwork after that happens.
        warning = self.video()
        self.title = Title(self.prefs)
        self.refresh()
        if warning:
            self.title.message = warning

    def refresh(self):
        exists = checkpoint.exists(self.path)
        saved,err = checkpoint.load(Adventure,self.path) if exists else (None,None)
        self.title.refresh(exists,saved,err)

    def video(self):
        warning = None
        try:
            self.screen = preferences.set_video(self.prefs)
        except pg.error:
            self.prefs.values.update(fullscreen=False,width=960)
            self.screen = preferences.set_video(self.prefs)
            warning = "That display mode isn't available. Using windowed mode."
        self.layout()
        return warning

    def cancel_gestures(self):
        self.stick.release()
        self.drag_source = self.slider = None
        self.title.drag = False
        if self.game:
            self.game.hover = None

    def layout(self):
        self.display_size = self.screen.get_size()
        self.browser = preferences.browser_size()
        size = responsive.canvas_size(self.browser or self.display_size,self.touch)
        if not self.canvas or self.canvas.get_size()!=size:
            if self.canvas is not None:
                self.cancel_gestures()
            self.canvas = hd.Canvas(size) if self.browser else pg.Surface(size)
            self.panel = None if size==(1200,675) else responsive.Panel(self.canvas)

    def launch(self,action):
        if action=="new":
            adventure = Adventure()
            error = checkpoint.save(adventure,self.path)
        else:
            adventure,error = checkpoint.load(Adventure,self.path)
        if error:
            self.refresh()
            self.title.message = error
            return
        self.title.music.stop()
        self.game = Game(self.path, self.prefs, adventure)
        if action=="continue":
            self.game.welcome()

    def title_pointer(self,e,pos,source):
        # Capture the slider until release, including drags outside the track.
        if self.title.drag:
            if source!=self.drag_source:
                return
            if self.slider:
                pos = self.slider(pos)
        elif self.panel:
            target = next((a for r,a in self.panel.buttons if r.collidepoint(pos)),None)
            if target is None:
                return
            if isinstance(target,int):
                if e.type==pg.MOUSEBUTTONDOWN:
                    return self.title.key(pg.event.Event(pg.KEYDOWN,key=target))
                return
            self.slider = target if callable(target) else None
            pos = self.slider(pos) if self.slider else target
        action = self.title.pointer(e,pos)
        self.drag_source = source if self.title.drag else None
        return action

    def event(self,e):
        if e.type in (pg.QUIT,pg.APP_TERMINATING):
            self.running = False
            return
        if e.type in (pg.WINDOWFOCUSLOST,pg.WINDOWMINIMIZED,pg.APP_WILLENTERBACKGROUND,
                      pg.WINDOWSIZECHANGED,pg.WINDOWRESIZED,pg.VIDEORESIZE):
            self.cancel_gestures()
            if e.type==pg.APP_WILLENTERBACKGROUND and self.game:
                self.game.save()
            return
        source = "mouse"
        if e.type in (pg.FINGERDOWN,pg.FINGERMOTION,pg.FINGERUP):
            self.touch = True
            source = (getattr(e,"touch_id",0),e.finger_id)
            w,h = self.screen.get_size()
            kind = {pg.FINGERDOWN:pg.MOUSEBUTTONDOWN,pg.FINGERMOTION:pg.MOUSEMOTION,
                    pg.FINGERUP:pg.MOUSEBUTTONUP}[e.type]
            e = pg.event.Event(kind,pos=(int(e.x*w),int(e.y*h)),button=1)
        elif e.type==pg.KEYDOWN:
            if e.key==pg.K_AC_BACK:
                e = pg.event.Event(pg.KEYDOWN,key=pg.K_ESCAPE,unicode="")
        elif e.type in (pg.MOUSEMOTION,pg.MOUSEBUTTONDOWN,pg.MOUSEBUTTONUP):
            # SDL may report a matching mouse press for each finger press.
            if getattr(e,"touch",False) or getattr(e,"button",1)!=1:
                return
        else:
            return
        if e.type!=pg.KEYDOWN:
            captured = source==self.stick.owner or source==self.drag_source
            pos = preferences.canvas_point(self.screen,e.pos,self.canvas.get_size(),captured)
        if self.game is not None:
            if e.type==pg.KEYDOWN:
                self.game.key(e)
            elif self.panel and not self.game.paused and self.stick.handle(source,pos,e.type):
                return
            elif e.type==pg.MOUSEBUTTONDOWN or (e.type==pg.MOUSEMOTION and source=="mouse"):
                self.game.pointer(pos,e.type==pg.MOUSEBUTTONDOWN)
                if source!="mouse":
                    self.game.hover = None
            if self.game.paused or not self.game.running:
                self.stick.release()
            if not self.game.running:
                self.game.save()
                if self.game.error:
                    self.game.running = True
                    self.game.q.say(self.game.error)
                    return
                self.game = None
                if self.panel:
                    self.panel.buttons.clear()
                self.prefs.apply_sound(self.title.chimes)
                self.refresh()
            return
        if e.type==pg.KEYDOWN:
            action = self.title.key(e)
        else:
            action = self.title_pointer(e,pos,source)
        if action=="quit":
            self.running = False
        elif action in ("new","continue"):
            self.launch(action)
        elif action=="video":
            self.title.message = self.video() or ""

    def frame(self,dt):
        # pygame-ce resizes the display surface in place. Reflow at frame
        # boundaries so the first touch activates what was actually visible.
        browser = preferences.browser_size()
        if browser:
            pixels = preferences.browser_pixels(browser)
            if pixels!=self.display_size:
                self.screen = pg.display.set_mode(pixels)
        if browser!=self.browser or self.screen.get_size()!=self.display_size:
            self.cancel_gestures()
            self.layout()
        elif self.touch and not self.panel and not self.title.drag:
            self.layout()
        if self.game is None:
            self.title.update(dt)
            if self.panel:
                self.panel.buttons.clear()
                self.title.art.draw(None,self.title.t,self.prefs.density)
                responsive.cover(self.title.art.frame,self.canvas,(336,135))
                compact_title.draw(self.panel,self.title)
            else:
                self.title.draw(self.canvas)
        else:
            d = self.stick.direction or self.prefs.movement(pg.key.get_pressed())
            self.game.update(d,dt)
            self.game.draw(self.canvas,self.game.walk.strength>0,self.panel,self.stick)
        if self.browser:
            if self.canvas.present(self.screen):
                return
        elif self.screen.get_size()==self.canvas.get_size():
            self.screen.blit(self.canvas,(0,0))
        else:
            self.screen.fill(DARK)
            rect = preferences.viewport(self.screen,self.canvas.get_size())
            if rect.w and rect.h:
                pg.transform.smoothscale(self.canvas,rect.size,self.screen.subsurface(rect))
        pg.display.flip()

    def close(self):
        if self.game is not None:
            self.game.save()
        elif self.title.page=="options":
            self.prefs.save()
        self.title.music.stop()


async def main():
    pg.mixer.pre_init(44100,-16,2,512)
    pg.init()
    pg.display.set_caption("Briarbell   /   The Eight Realms")
    app = Application()
    clock = pg.time.Clock()
    deadline = time.perf_counter()
    while app.running:
        fps = app.prefs.values["fps"]
        if app.browser:
            # Yield to Pygbag between frames instead of blocking the browser
            # thread in SDL's frame limiter. Keep the selected frame rate.
            now = time.perf_counter()
            if now < deadline-.001:
                await asyncio.sleep(0)
                continue
            deadline = max(now,deadline+1/fps)
        dt = min(.05,clock.tick(0 if app.browser else fps)/1000)
        for e in pg.event.get():
            app.event(e)
            if not app.running:
                break
        if app.running:
            app.frame(dt)
        await asyncio.sleep(0)
    app.close()
    ui.font.cache_clear()
    battle_art.font.cache_clear()
    phrase.cache_clear()
    pg.quit()


if __name__ == "__main__":
    asyncio.run(main())
