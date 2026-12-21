"""Local maps, shops and Pip's purse."""
import math
import random
import pygame as pg
from patrol import figure

HOUSES = {232:"Oak Smithy",702:"Bram's Bakery",991:"Moon Apothecary"}
WEST, EAST = "Fernwood", "Amber Shore"
# Price, description, stackable
GOODS = {
    "Steel sword": (35, "+5 damage with every slash", False),
    "Chain vest": (30, "+16 maximum health", False),
    "Honey loaf": (8, "Eat with Enter for +12 HP in your next battle", True),
    "Trail boots": (22, "Walk 30% faster", False),
    "Red potion": (6, "Extra heal after both free battle potions", True),
    "Star charm": (38, "+12 damage on correct math runes", False),
}
STOCK = dict(zip(HOUSES.values(),[list(GOODS)[i:i+2] for i in (0,2,4)]))
INK = "#241c31"


def room(name):
    s = pg.Surface((480,270))
    s.fill(INK)
    rng = random.Random(711)
    def r(c,x,y,w,h):
        pg.draw.rect(s,c,(x,y,w,h))
    def circle(c,x,y,size):
        pg.draw.circle(s,c,(x,y),size)
    idx = list(STOCK).index(name)
    accent = ["#983d39","#358477","#684a93"][idx]
    r("#472838",25,36,430,207)
    for y in range(40,236,10):
        for x in range(32,448,52):
            r(rng.choice(["#855042","#915940","#a06347"]),x,y,51,9)
            r("#bc7852",x,y,51,1)
    r("#583240",30,39,420,89)
    for x in (31,148,322,437):
        r("#331f33",x,39,12,94)
        r("#a26042",x+2,39,3,91)
    r("#352339",32,123,416,7)
    for x in (172,260):
        r(INK,x,50,46,59)
        for dx in (4,24):
            for dy in (4,30):
                r("#ffbf76",x+dx,50+dy,18,24)
                r("#fff1ae",x+dx,50+dy,18,10)
        r("#c88952",x-3,107,52,4)
    for x in (54,340):
        r("#352336",x,50,86,77)
        for y in (71,95,119):
            r("#bc7852",x,y,86,4)
            for a in range(x+10,x+84,17):
                if idx==0:
                    r("#94b7cd",a,y-17,3,12)
                    r("#ffc864",a-4,y-6,11,2)
                    r("#a47558",a,y-4,3,4)
                elif idx==1:
                    pg.draw.ellipse(s,"#df8e42",(a-7,y-10,15,10))
                    for dx in (-4,0,4):
                        r("#ffe19a",a+dx,y-8,2,5)
                else:
                    r("#f0cd95",a-2,y-15,4,8)
                    circle(rng.choice(["#a68aff","#ff728a","#55deb7"]),a,y-6,6)
                    circle("#ffefd4",a-2,y-8,2)
    r(accent,148,145,184,80)
    pg.draw.rect(s,"#e6b769",(153,150,174,70),2)
    for x in range(163,323,15):
        pg.draw.polygon(s,"#dfac62",[(x,208),(x+4,212),(x,216),(x-4,212)])
    r(INK,202,221,76,20)
    r("#f7cf83",205,225,70,4)
    pg.draw.polygon(s,"#ffe8a4",[(235,231),(245,231),(240,237)])
    merchant = figure([4,2,3][idx])
    s.blit(merchant,(224,84))
    r("#381f2d",160,121,160,28)
    r("#b5673e",163,126,154,20)
    r("#ffc678",159,121,162,5)
    for x in range(167,312,18):
        r("#794135",x,127,2,18)
    if idx==0:
        r("#453647",58,108,71,34)
        r(INK,70,115,47,27)
        for x in range(78,115,9):
            circle("#ff6537",x,133,8)
            circle("#ffd665",x,136,5)
    elif idx==1:
        for x in (175,190,205):
            circle("#e29448",x,115,7)
            r("#ffdf83",x-2,111,3,6)
    else:
        for x in (76,390):
            r("#bd6745",x-8,132,16,13)
            for dx in (-9,0,9):
                circle("#54a773",x+dx,127-abs(dx)//2,8)
    return s


def wild(name):
    rng = random.Random(73)
    s = pg.Surface((480,270))
    wood = name==WEST
    s.fill("#416b51" if wood else "#e7b678")
    for j in range(2300):
        x,y = rng.randrange(480),rng.randrange(270)
        pg.draw.rect(s,rng.choice(("#7d9b50","#34604b") if wood else ("#ffdb91","#c78f68")),(x,y,4,2))
    for x in range(480):
        y = 153+int(16*math.sin(x/60))
        pg.draw.line(s,"#b88657" if wood else "#f4c582",(x,y-15),(x,y+15))
        if not wood:
            h = int(80+9*math.sin(x/34))
            for dy,c in [(0,"#fff4ba"),(4,"#69d5cc"),(15,"#458dae"),(48,"#3f6589")]:
                pg.draw.line(s,c,(x,0),(x,h-dy))
    if wood:
        for x in range(0,500,24):
            pg.draw.rect(s,"#503545",(x-5,40,12,54))
            for y in (75,54,33):
                pg.draw.polygon(s,rng.choice(["#214453","#285850","#357356"]),[(x-32,y),(x,y-58),(x+32,y)])
    else:
        for x in range(12,490,49):
            pg.draw.rect(s,"#c2eff5",(x,rng.randrange(45,67),26,2))
        for x in (180,223,266):
            pg.draw.rect(s,INK,(x,47,6,66))
        for y in range(51,107,8):
            pg.draw.rect(s,"#985f48",(176,y,100,7))
    for x in range(0,500,13):
        pg.draw.circle(s,"#203745" if wood else "#945c50",(x,rng.randrange(249,264)),22)
    return s


class Travel:
    def __init__(self):
        self.coins = 30
        self.bag = {}
        self.fed = False
        self.place = self.menu = None
        self.cursor = 0
        self.note = ""
        self.pos = pg.Vector2()
        self.collected = set()
        self.caches = [(72,118),(145,198),(240,143),(333,115),(403,204)]
        self.hero = figure(4)

    def speed(self):
        return 1.3 if "Trail boots" in self.bag else 1

    def spend_item(self,item):
        self.bag[item] -= 1
        if not self.bag[item]:
            del self.bag[item]

    def target(self,q):
        if not self.place:
            x,y = q.pos
            for door,name in HOUSES.items():
                if abs(x-door)<=19 and y<=161:
                    return name
            if x<=49:
                return WEST
            if x>=1111:
                return EAST
        elif self.place in STOCK:
            if abs(self.pos.x-240)<74 and self.pos.y<=176:
                return "Shop"
            if abs(self.pos.x-240)<45 and self.pos.y>=205:
                return "Exit"
        elif (self.place==WEST and self.pos.x>=435) or (self.place==EAST and self.pos.x<=45):
            return "Exit"

    def interact(self,q):
        dest = self.target(q)
        if not dest:
            if not self.place:
                q.interact()
        elif dest=="Shop":
            self.open("Shop")
        elif dest=="Exit":
            self.place = None
            q.say("Back in Briarbell.")
        else:
            self.place = dest
            self.background = room(dest) if dest in STOCK else wild(dest)
            self.pos.update((240,193) if dest in STOCK else (408 if dest==WEST else 72,158))
            q.timer = 0

    def update(self,q,d,dt):
        if not self.place:
            q.update(d,dt)
            return
        q.timer -= dt
        if d:
            self.pos += d.normalize()*110*self.speed()*dt
        indoor = self.place in STOCK
        self.pos.x = max(48 if indoor else 16,min(432 if indoor else 464,self.pos.x))
        self.pos.y = max(155 if indoor else 108,min(225,self.pos.y))
        if not indoor:
            for p in self.caches:
                key = (self.place,p)
                if key not in self.collected and self.pos.distance_to(p)<15:
                    self.collected.add(key)
                    self.coins += 8
                    q.say("Found a purse with 8 crowns!")

    def open(self,menu):
        self.menu,self.cursor,self.note = menu,0,""

    def key(self,e):
        items = STOCK[self.place] if self.menu=="Shop" else list(self.bag)
        if e.key in (pg.K_ESCAPE,pg.K_i):
            self.menu = None
        elif items:
            if e.key in (pg.K_DOWN,pg.K_s,pg.K_UP,pg.K_w):
                self.cursor = (self.cursor+(1 if e.key in (pg.K_DOWN,pg.K_s) else -1))%len(items)
                self.note = ""
            elif e.key in (pg.K_RETURN,pg.K_KP_ENTER):
                item = items[self.cursor]
                cost,_,stack = GOODS[item]
                if self.menu=="Shop":
                    if not stack and item in self.bag:
                        self.note = "Already equipped."
                    elif self.coins<cost:
                        self.note = "You need more crowns."
                    else:
                        self.coins -= cost
                        self.bag[item] = self.bag.get(item,0)+1
                        self.note = item+" added to inventory."
                elif item=="Honey loaf" and not self.fed:
                    self.spend_item(item)
                    self.fed = True
                    self.cursor = 0
                    self.note = "Well fed! +12 HP in your next battle."
                else:
                    self.note = "Already well fed." if item=="Honey loaf" else "Use with 4 in battle." if stack else "Equipped automatically."

    def draw(self,q,village,t,moving,left):
        if not self.place:
            s = village.draw(q,t,moving,left)
            for x in HOUSES:
                a = x-round(village.cam)+240
                pg.draw.polygon(s,"#ffe984",[(a-5,110),(a+5,110),(a,116)])
            return s
        s = self.background.copy()
        if self.place not in STOCK:
            for x,y in self.caches:
                if (self.place,(x,y)) not in self.collected:
                    h = y+round(math.sin(4*t+x)*2)
                    pg.draw.circle(s,INK,(x,h),8)
                    pg.draw.circle(s,"#ffbc33",(x,h),6)
                    pg.draw.rect(s,"#fff5bb",(x-1,h-4,2,8))
        x,y = self.pos
        pg.draw.ellipse(s,"#543840",(x-14,y-4,28,8))
        actor = pg.transform.flip(self.hero,left,False)
        s.blit(actor,(x-16,y-48-(int(abs(math.sin(t*10))*3) if moving else 0)))
        return s

    def draw_menu(self,canvas,q,buttons):
        from shop_ui import draw
        draw(canvas,q,GOODS,STOCK,buttons)
