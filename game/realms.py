"""Tile navigation and field encounters for the six realms beyond Frostfall."""
from collections import deque
from functools import lru_cache
import math
import pygame as pg

from frostfall import chest, halo, owl
from realm_data import LAYOUTS, ENEMIES, COLORS, GUIDES, PUZZLES, NAMES

INK = "#19213b"
GOLD = "#ffda78"
V = pg.Vector2


def cleared(q, level):
    return len(q.done)==4 if level==1 else 3 in q.patrol.victories[level-1]


def unlocked(q):
    return next((n for n in range(1,8) if not cleared(q,n)),8)


def enter(q, level):
    if not 1 <= level <= unlocked(q):
        q.say("Complete the current chapter to reach the next realm.")
        return False
    q.patrol.level = level
    if level==1:
        q.say("Welcome home. Press F1 to choose a realm or {L} to resume the journey.")
    elif level==2:
        q.say("Talk to the owl beside the path." if not q.frost.visited else "The watchfires await. {J} opens your map.")
        q.frost.visited = True
    else:
        q.patrol.realm_foes = q.region.foes
        q.say(f"{q.region.guide}   /   "+GUIDES[level][2] if not cleared(q,level)
              else f"Welcome back to {NAMES[level-1]}. The roads are safe.")
    return True


def center(cell):
    x,y = cell
    return 120+x*80,160+y*80


def tile(point):
    return int((point[0]-80)//80),int((point[1]-120)//80)


@lru_cache(maxsize=2)
def terrain(level):
    from realm_art import RealmArt
    return RealmArt(level, LAYOUTS[level])


class Realm:
    def __init__(self,level):
        self.level = level
        self.layout = LAYOUTS[level]
        self.color = COLORS[level-1]
        self.guide,self.kind,_,self.names = GUIDES[level]
        spots = [(char,center((x,y))) for y,row in enumerate(self.layout) for x,char in enumerate(row)]
        locations = dict(spots)
        self.pos = V(locations["s"])
        self.npc = locations["n"]
        self.gate = locations["|"]
        self.chests = [pt for c,pt in spots if c=="x"]
        self.sites = [locations[key] for key in "abc"]
        self.foes = [(locations[k],name,hp,power,self.color)
                     for k,(name,hp,power) in zip("123*",ENEMIES[level])]
        self.lit = set()
        self.treasures = set()
        self.met = False
        self.lock = None
        self.tracked = None
        self.timer = 0
        self.frame = None

    def walkable(self,cell):
        x,y = cell
        if not (0<=x<19 and 0<=y<9):
            return False
        char = self.layout[y][x]
        return char!="#" and (char!="|" or len(self.lit)==3)

    def path(self,point):
        """Route through cell centers, never pointing through an impassable bank."""
        start,end = tile(self.pos),tile(point)
        queue = deque([start])
        prev = {start:None}
        while queue:
            current = queue.popleft()
            if current==end:
                path = []
                while current!=start:
                    path.append(center(current))
                    current = prev[current]
                return path[::-1]
            x,y = current
            for cell in ((x+1,y),(x,y+1),(x-1,y),(x,y-1)):
                if cell not in prev and self.walkable(cell):
                    prev[cell] = current
                    queue.append(cell)
        return []

    def update(self,q,d,dt):
        q.timer -= dt
        self.timer = max(0,self.timer-dt)
        if not d:
            return
        step = d.normalize()*134*q.travel.speed()*min(dt,.05)
        for axis in (0,1):
            candidate = self.pos.copy()
            candidate[axis] += step[axis]
            if self.walkable(tile(candidate)):
                self.pos = candidate

    def target(self,q):
        foe = q.patrol.nearest(self.pos)
        if foe is not None:
            return "Battle",foe
        if self.pos.distance_to(self.npc)<38:
            return "Talk to "+self.guide,0
        for i,point in enumerate(self.sites):
            if i not in self.lit and self.pos.distance_to(point)<37:
                return "Inspect "+self.kind,i
        for i,point in enumerate(self.chests):
            if i not in self.treasures and self.pos.distance_to(point)<35:
                return "Open chest",i
        if len(self.lit)<3 and self.pos.distance_to(self.gate)<66:
            return "Inspect gate",0

    def interact(self,q):
        target = self.target(q)
        if not target:
            return
        action,i = target
        p = q.patrol
        if action=="Battle":
            if i==3 and len(self.lit)<3:
                q.say("Restore all three seals before facing the guardian.")
            else:
                p.start(i,q)
        elif action=="Open chest":
            self.treasures.add(i)
            item = ("Red potion","Honey loaf","Red potion")[i]
            bag = q.travel.bag
            bag[item] = bag.get(item,0)+1
            q.travel.coins += 10
            q.say(f"{item} and 10 crowns found. Open your bag with "+"{I}.")
        elif action.startswith("Talk"):
            self.met = True
            if 3 in p.defeated:
                q.say(f"{self.guide}   /   Pip, the paths are safe again. Thank you.")
            elif len(self.lit)==3:
                q.say(f"{self.guide}   /   The gate is open. The {self.foes[3][1]} awaits.")
            else:
                q.say(f"{self.guide}   /   Defeat the three sentinels. "+GUIDES[self.level][2])
        elif action=="Inspect gate":
            q.say("Restore all three seals to open the gate. Press {J} for your map.")
        elif i not in p.defeated:
            self.tracked = i
            q.say(f"Defeat the {self.foes[i][1]} to release this seal. Follow the guide lights.")
        else:
            self.lock = i
            self.entry = ""
            self.hint = False
            self.heat = 0
            self.tracked = i
            self.replay(q)

    @property
    def puzzle(self):
        return PUZZLES[self.level][self.lock]

    @property
    def mode(self):
        if self.level==8:
            return ("echo","heat","number")[self.lock]
        return {4:"echo",6:"heat"}.get(self.level,"number")

    def replay(self,q):
        if self.mode=="echo":
            self.entry = ""
            self.listen = pg.time.get_ticks()
            self.last_note = -1

    def echo_step(self,q):
        j = (pg.time.get_ticks()-self.listen)//520
        if j>=len(self.puzzle[1]):
            return None
        digit = int(self.puzzle[1][j])
        if self.last_note!=j:
            q.chimes.play((60,64,67,72)[digit-1])
            self.last_note = j
        return digit if (pg.time.get_ticks()-self.listen)%520<400 else None

    def answer(self,e,q):
        k = e.key
        if k==pg.K_ESCAPE:
            self.lock = None
            return
        submit = k in (pg.K_RETURN,pg.K_KP_ENTER)
        if self.mode=="heat":
            _,target,up,down = self.puzzle
            if k==pg.K_RIGHT:
                self.heat = min(40,self.heat+up)
            elif k==pg.K_LEFT:
                self.heat = max(0,self.heat-down)
            elif k==pg.K_BACKSPACE:
                self.heat = 0
            if not submit:
                return
            correct = self.heat==target
        else:
            echo = self.mode=="echo"
            if echo and k==pg.K_SPACE:
                self.replay(q)
                return
            if k==pg.K_BACKSPACE:
                self.entry = self.entry[:-1]
                return
            if not submit:
                digit = getattr(e,"unicode","")
                if digit and digit in ("1234" if echo else "0123456789") and len(self.entry)<8:
                    self.entry += digit
                    if echo:
                        q.chimes.play((60,64,67,72)[int(digit)-1])
                return
            if not self.entry:
                return
            correct = self.entry==self.puzzle[1] if echo else int(self.entry)==self.puzzle[2]
        if not correct:
            self.hint = True
            self.entry = ""
            return
        self.lit.add(self.lock)
        self.spark = self.sites[self.lock]
        self.timer = 1
        self.lock = self.tracked = None
        q.travel.coins += 15
        q.say("All three seals restored! The gate is open.   +15 crowns" if len(self.lit)==3
              else "Seal restored!   +15 crowns     /     {J} opens your map.")

    def objective(self,q):
        done = q.patrol.defeated
        targets = {}
        for i in range(3):
            if i not in self.lit:
                if i in done:
                    targets[i] = ("Restore", self.names[i]+" "+self.kind, self.sites[i])
                else:
                    targets[i] = ("Defeat",self.foes[i][1],self.foes[i][0])
        if not targets:
            return None if 3 in done else ("Boss",self.foes[3][1],self.foes[3][0])
        if self.tracked not in targets:
            self.tracked = min(targets,key=lambda i:len(self.path(targets[i][2])))
        return targets[self.tracked]

    def track_next(self):
        remaining = [i for i in range(3) if i not in self.lit]
        if remaining:
            self.tracked = remaining[(remaining.index(self.tracked)+1)%len(remaining)] if self.tracked in remaining else remaining[0]

    def waypoints(self,q):
        obj = self.objective(q)
        if not obj:
            return []
        path = self.path(obj[2])
        # Approach the turn before directing Pip down the next corridor.
        if path:
            c = V(center(tile(self.pos)))
            delta = V(path[0])-c
            if abs(delta.normalize().cross(self.pos-c))>26:
                path.insert(0,tuple(c))
        return path or [obj[2]]

    def draw(self,q,t,moving,left):
        if self.frame is None:
            self.frame = pg.Surface((480,270))
        s = self.frame
        p = q.patrol
        cx = max(0,min(1200,round(self.pos.x)-240))
        cy = max(0,min(650,round(self.pos.y)-158))
        self.camera = (cx,cy)
        terrain(self.level).draw(s,self.camera,t,3 in p.defeated)
        way = self.waypoints(q)
        last = self.pos
        for point in way[:5]:
            distance = V(point).distance_to(last)
            for j in range(1,int(distance/15)+1):
                x,y = V(last).lerp(point,(j-.85+.7*(t%1))*15/distance)
                if V(x,y).distance_to(self.pos)>20:
                    pg.draw.circle(s,INK,(x-cx,y-cy),3)
                    pg.draw.circle(s,GOLD,(x-cx,y-cy),2)
            last = point
        gx,gy = self.gate[0]-cx,self.gate[1]-cy
        if -50<gx<530 and -50<gy<350:
            gate(s,gx,gy,self.lit,self.color)
        objects = [(self.pos,"pip",0),(self.npc,"guide",0)]
        objects.extend((pt,"site",i) for i,pt in enumerate(self.sites))
        objects.extend((pt,"chest",i) for i,pt in enumerate(self.chests))
        objects.extend((row[0],"enemy",i) for i,row in enumerate(self.foes) if i not in p.defeated)
        for point,kind,i in sorted(objects,key=lambda obj:obj[0][1]+(24 if obj[1]=="pip" else 0)):
            x,y = round(point[0])-cx,round(point[1])-cy
            if not (-70<x<550 and -20<y<365):
                continue
            pg.draw.ellipse(s,"#3a3247",(x-14,y-4,28,7))
            if kind=="site":
                seal(s,x,y,self.level,t,i in self.lit,i in p.defeated,self.color)
            elif kind=="guide":
                if self.level==8:
                    owl(s,x,y,t,self.met)
                else:
                    guide(s,x,y,t,self.level,self.met,self.color)
            elif kind=="chest":
                chest(s,x,y,i in self.treasures)
            elif kind=="enemy":
                image = p.field_sprite(i)
                if i==3:
                    image = pg.transform.scale_by(image,1.35)
                s.blit(image,image.get_rect(midbottom=(x,y-round(3*math.sin(t*4)))))
            else:
                bob = int(abs(math.sin(t*12))*3) if moving else 0
                s.blit(pg.transform.flip(p.hero,left,False),(x-16,y-48-bob))
                pg.draw.circle(s,self.color,(x-9,y-38-bob),3)
        if self.timer:
            for j in range(24):
                v = V((1-self.timer)*72,0).rotate(j*15)
                pg.draw.circle(s,GOLD,V(self.spark)+v-(cx,cy+30),2)
        for j in range(round(40*q.prefs.density)):
            x = int(j*137-cx*.5+t*9+math.sin(t+j)*6)%480
            y = int(j*79-cy*.6+t*(15 if self.level in (3,5) else -11))%270
            pg.draw.circle(s,self.color,(x,y),2 if j%7==0 else 1)
        return s


def gate(s,x,y,lit,color):
    if len(lit)<3:
        s.fill(INK,(x-40,y-40,80,80))
    for j in range(-4,5):
        for side in (-1,1):
            s.fill(color,(x+j*9,y+side*35,6,4))
    if len(lit)<3:
        for j in range(0,80,8):
            s.fill("#493649",(x-39+j,y-37,6,74))
    for i in range(3):
        a,b = x-21+i*21,y-(44 if len(lit)==3 else 0)
        pg.draw.circle(s,INK,(a,b),10)
        pg.draw.circle(s,GOLD if i in lit else "#837998",(a,b),6)


def guide(s,x,y,t,level,met,color):
    # Little hooded wardens with emblems in their local colours.
    y -= int(2*math.sin(3*t))
    pg.draw.polygon(s,INK,[(x,y-33),(x-15,y),(x+15,y)])
    pg.draw.polygon(s,color,[(x,y-27),(x-12,y-3),(x+12,y-3)])
    pg.draw.circle(s,INK,(x,y-29),15)
    pg.draw.circle(s,color,(x,y-29),13)
    pg.draw.circle(s,INK,(x,y-26),10)
    for sign in (-1,1):
        s.fill("#fff1af",(x+4*sign,y-29,2,5))
    pg.draw.circle(s,GOLD,(x,y-14),3)
    for i in range(level-2):
        pg.draw.circle(s,INK,(x-2*(level-3)+i*4,y-40),2)
    if not met:
        s.fill(INK,(x-3,y-62,7,15))
        s.fill(GOLD,(x-2,y-61,5,8))
        s.fill(GOLD,(x-2,y-51,5,3))


def seal(s,x,y,level,t,lit,ready,color):
    pg.draw.ellipse(s,INK,(x-21,y-11,42,16))
    pg.draw.ellipse(s,"#626084",(x-18,y-13,36,13))
    s.fill(INK,(x-10,y-26,20,18))
    s.fill("#9991a7",(x-7,y-23,14,13))
    y -= 40+int(2*math.sin(t*3))
    col = GOLD if lit else color if ready else "#a7a9c1"
    if lit or ready:
        halo(s,(x,y),45,(145,76,10) if lit else (32,55,75))
    pg.draw.circle(s,INK,(x,y),17)
    pg.draw.circle(s,col,(x,y),15,2)
    if level==3:
        for a in range(0,360,72):
            pg.draw.circle(s,col,V(x,y)+V(0,7).rotate(a),5)
        pg.draw.circle(s,INK,(x,y),4)
    elif level==4:
        for dy in (-4,4):
            pg.draw.lines(s,col,False,[(x+j,y+dy+round(2*math.sin(j*.4))) for j in range(-10,11)],2)
    elif level==6:
        pg.draw.polygon(s,col,[(x-9,y+7),(x-5,y-6),(x,y),(x+5,y-12),(x+9,y+6),(x,y+11)])
    elif level==7:
        pg.draw.lines(s,col,False,[(x,y-10),(x,y),(x+7,y+2)],3)
    else:
        n = 5 if level==8 else 8
        pg.draw.polygon(s,col,[V(x,y)+V(0,-12 if i%2==0 else -5).rotate(i*180/n) for i in range(n*2)])

