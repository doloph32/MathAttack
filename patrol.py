"""Briarbell's patrol and the village accounts."""
import random
from frostfall import FOES as ICE
from battle_art import snow_beast, duel, task_board
from beasts import guardian
import pygame as pg

FOES = [
    ((279, 163), "Dew slime", 36, 6, "#4ccbb3"),
    ((513, 218), "Thorn bat", 52, 8, "#ae83dc"),
    ((836, 177), "Ember imp", 68, 10, "#ee7852"),
    ((1018, 215), "Crown warden", 108, 13, "#b578bd"),
]
TASKS = [
    ("Bram's bakery", "Bram bakes 4 trays of 8 buns. He sells 13. How many remain?", 19),
    ("Fern's garden", "Fern shares 54 roses equally among 6 baskets. How many in each?", 9),
    ("Orin's tower", "A square floor has sides of 7 tiles. How many tiles cover it?", 49),
]


def figure(kind):
    """Pixel figures painted back to front on a shared skeleton."""
    s = pg.Surface((32,48),pg.SRCALPHA)
    ink, gold, skin = "#231d32","#ffd078","#efb389"
    cloth = ["#36778a","#467858","#ae4939","#684486","#365786"][kind]
    dark = pg.Color(cloth).lerp(ink,.56)
    light = pg.Color(cloth).lerp("white",.32)
    def poly(c,*pts):
        pg.draw.polygon(s,c,pts)
    def rect(c,x,y,w,h):
        s.fill(c,(x,y,w,h))
    def oval(c,x,y,w,h):
        pg.draw.ellipse(s,c,(x,y,w,h))
    if kind in (0,1):
        for x in (10,18):
            oval(ink,x,0,6,17)
            oval("#fff0ce" if not kind else "#c76336",x+1,1,4,14)
            rect("#e98e80",x+2,4,2,8)
    if kind==4:
        poly("#932d42",(11,23),(0,42),(15,39),(22,25))
        poly("#e45048",(10,25),(2,39),(7,37))
    for x in (10,17):
        rect(ink,x,32,6,15)
        rect("#695466",x+1,34,3,7)
        rect("#95513c",x+1,40,4,5)
        rect(ink,x-1,45,8,3)
        rect("#d78951",x,45,5,1)
    poly(ink,(8,22),(23,22),(26,39),(6,39))
    poly(dark,(9,23),(22,23),(24,38),(8,38))
    poly(cloth,(10,23),(18,23),(16,37),(8,37))
    rect(light,11,24,2,12)
    rect("#623339",9,30,14,3)
    rect(gold,14,30,4,3)
    for x in (5,22):
        oval(ink,x,22,6,15)
        rect(cloth,x+1,25,4,8)
        rect(light,x+1,25,1,7)
        rect(skin,x+1,33,4,3)
        oval("#b6c7d7" if kind==4 else light,x,22,6,6)
    oval(ink,7,8,18,17)
    hair = ["#fff3da","#e37a3e","#874332","#bfb8c9","#604054"][kind]
    oval(hair,8,9,16,15)
    oval(skin if kind>1 else hair,10,11,13,13)
    rect("#bc7056",12,21,9,2)
    for x in (13,19):
        rect("#703e36",x-1,15,4,1)
        rect(ink,x,16,2,3)
        rect("white",x,16,1,1)
    rect("#9c5147",16,20,3,1)
    if kind<2:
        oval("#fff3da",12,19,10,4)
        rect(ink,16,19,2,2)
    if kind==2:
        for x in (6,11,17):
            oval("#fff5dc",x,4-(x==11)*3,10,10)
        rect("#d6bcb1",8,12,16,3)
        rect("#f2e0bb",12,25,9,13)
    if kind==3:
        poly("#eee2d6",(10,19),(17,30),(23,19),(17,22))
        poly(cloth,(2,14),(11,9),(18,0),(22,9),(30,14))
        rect(gold,10,10,13,2)
    if kind==4:
        poly("#e64a42",(4,8),(8,1),(17,0),(19,9),(14,7),(12,4))
        oval("#667791",6,6,20,17)
        oval("#c5dbea",7,6,15,14)
        rect("#fff3dc",11,8,3,5)
        rect("#423248",6,15,20,7)
        rect(gold,6,13,21,2)
        for x in (13,20):
            rect("#ffddad",x,17,3,2)
        rect("#922a3e",8,22,16,4)
        rect("#f15747",9,22,14,2)
        poly("#c8edff",(26,32),(29,15),(31,12),(29,32))
        rect(gold,24,31,8,2)
    return s


def monster(i, roster=FOES):
    s = pg.Surface((40,34),pg.SRCALPHA)
    color = pg.Color(roster[i][4])
    shade = color.lerp("#191329",.58)
    for sign in (-1,1):
        def wing(c,pts):
            pg.draw.polygon(s,c,[(20+sign*x,y) for x,y in pts])
        if i:
            wing(shade,[(6,19),(14,6),(20,4),(17,23),(13,18),(7,26)])
            wing(color,[(8,18),(17,8),(15,17),(13,14)])
        if i>=2:
            wing("#ffce75",[(3,11),(10,1),(9,16)])
    pg.draw.ellipse(s,shade,(6,10,28,23))
    pg.draw.ellipse(s,color,(7,9,25,20))
    pg.draw.ellipse(s,color.lerp("white",.6),(11,11,7,3))
    for x in (13,23):
        s.fill("#271936",(x,17,4,6))
        s.fill("#fff5ce",(x,17,2,2))
    s.fill(shade,(17,24,6,2))
    if i==3:
        pg.draw.polygon(s,"#ffca55",[(11,11),(9,2),(16,6),(20,0),(24,6),(31,2),(29,11)])
    return s


class Patrol:
    def __init__(self):
        self.level = 1
        self.victories = [set() for _ in range(8)]
        self.realm_foes = []
        self.ice_images = [snow_beast(i) for i in range(4)]
        self.enemy = None
        self.page = None
        self.solved = 0
        self.answer = self.note = ""
        self.hero = figure(4)
        self.images = [monster(i) for i in range(4)]

    @property
    def second(self):
        return self.level == 2

    @second.setter
    def second(self, active):
        self.level = 2 if active else 1

    @property
    def defeated(self):
        return self.victories[self.level - 1]

    @property
    def roster(self):
        if self.level >= 3:
            return self.realm_foes
        return ICE if self.second else FOES

    def field_sprite(self, index):
        if self.level >= 3:
            return guardian(self.level, index)
        return (self.ice_images if self.second else self.images)[index]

    @property
    def rank(self):
        return max(0,self.level-2)

    @property
    def heavy(self):
        return self.turn % 3 == 0

    @property
    def enraged(self):
        return self.level >= 2 and self.enemy == 3 and self.foe * 2 <= self.roster[3][2]

    @property
    def incoming(self):
        power = self.roster[self.enemy][3] + 2 * self.enraged
        return power * (2 if self.heavy else 1)

    @property
    def counter(self):
        if self.heavy:
            return (20 if self.enraged else 14) + 4*self.rank
        return 0 if self.rank else 3

    def nearest(self,pos):
        return next((i for i,(p,*_) in enumerate(self.roster) if i not in self.defeated and pos.distance_to(p)<32),None)

    def start(self,i,q):
        if i in self.defeated:
            return
        if i==3 and len(self.defeated)<3:
            q.say("The way is sealed. Defeat the three guardians first.")
            return
        self.enemy = i
        wins = sum(map(len,self.victories))
        self.hp = self.maximum = 48+6*wins+4*self.solved
        self.preferences = getattr(q,'prefs',None)
        self.store = q.travel
        bag = self.store.bag
        self.maximum += 16*("Chain vest" in bag)+12*self.store.fed
        self.store.fed = False
        self.hp = self.maximum
        self.slash = 11+wins+5*("Steel sword" in bag)
        self.heal = 36 + 6*self.rank
        self.rune = 32+7*self.rank+12*("Star charm" in bag)
        self.free = 2
        self.potions = self.free+bag.get("Red potion",0)
        self.turn = 1
        self.last_hit = -1000
        self.last_dealt = self.last_taken = 0
        self.blocked = False
        self.foe = self.roster[i][2]
        self.note = "Every third enemy strike hits twice as hard. Guard to counter it."

    def quiz(self):
        a,b = random.randint(3,12),random.randint(2,9)
        unknown = random.randint(1,12)
        self.prompt,self.result = random.choice([
            (f"{a} x {b}",a*b),(f"{a*b} / {b}",a),
            (f"{a*b} - {b}",a*b-b),(f"{a} + {b} x 3",a+b*3),
            (f"Solve  {b}x + {a} = {a+b*unknown}     x",unknown)])
        if self.level >= 3 or (self.second and self.enemy >= 2):
            self.prompt,self.result = random.choice([
                (f"({a} + {b}) x 3", (a+b)*3),
                (f"{a*b} / {b} + {unknown}", a+unknown),
                (f"({a*b} + {b}) / {b}", a+1),
                (f"Solve {b}x + {a} = {a+b*unknown}     x",unknown)])
        if self.level >= 6:
            self.prompt,self.result = random.choice([
                (f"({a} + {b}) x {unknown}", (a+b)*unknown),
                (f"({a*b} + {unknown*b}) / {b}", a+unknown),
                (f"Find x     {b}(x + {a}) = {b*(unknown+a)}     x",unknown),
                (f"{a*b} - {b} x {a-2} + {unknown}",2*b+unknown)])
        self.page = "spell"
        self.answer = ""

    def key(self,e,q):
        key = e.key
        if key==pg.K_ESCAPE:
            self.enemy = self.page = None
            self.answer = ""
            return
        if self.page:
            # Editing an answer never resolves a turn. Only a submitted rune can.
            if key == pg.K_BACKSPACE:
                self.answer = self.answer[:-1]
                return
            if key not in (pg.K_RETURN, pg.K_KP_ENTER):
                digit = getattr(e, "unicode", "")
                if len(digit) == 1 and digit.isdecimal() and len(self.answer) < 5:
                    self.answer += digit
                return
            if not self.answer:
                return
            value = int(self.answer)
            self.answer = ""
            if self.page == "tasks":
                if self.solved < len(TASKS):
                    if value == TASKS[self.solved][2]:
                        self.solved += 1
                        q.travel.coins += 10
                        self.note = "Correct! +10 crowns and +4 maximum HP in every battle."
                    else:
                        self.note = "Try again. You can take your time."
                return
            self.page = None
            hit = self.rune if value == self.result else 0
            self.note = "Rune strike!" if hit else f"Miss! The answer was {self.result}."
        elif key==pg.K_1:
            hit = self.slash
            self.note = "Sword slash!"
        elif key==pg.K_2:
            self.quiz()
            return
        elif key==pg.K_3:
            hit = self.counter
            self.note = "Blocked and countered!" if hit else "Guard held. Counter on a heavy turn."
        elif key==pg.K_4 and self.potions and self.hp<self.maximum:
            self.hp = min(self.maximum,self.hp+self.heal)
            self.potions -= 1
            if self.free:
                self.free -= 1
            else:
                self.store.spend_item("Red potion")
            hit = 0
            self.note = "Drank a potion."
        else:
            return
        # Resolve exactly the strike that was telegraphed before the player acted.
        was_enraged = self.enraged
        self.blocked = key == pg.K_3
        damage = 0 if self.blocked else self.incoming
        self.last_hit = pg.time.get_ticks()
        self.last_dealt, self.last_taken = hit, damage
        self.foe -= hit
        if self.foe<=0:
            self.defeated.add(self.enemy)
            q.travel.coins += 20
            q.say(self.roster[self.enemy][1]+" defeated!  +20 crowns, +6 maximum HP and +1 sword damage.")
            if self.second and self.enemy==3:
                q.say("Level 2 complete! The Winter King falls and the pass reopens. +20 crowns.")
            self.enemy = None
            return
        self.hp -= damage
        self.note += f"   You dealt {hit} and took {damage} damage."
        if self.enraged and not was_enraged:
            self.note = f"Second phase! Enemy power rises by 2. Guard a heavy attack to counter for {20+4*self.rank}."
        self.turn += 1
        if self.hp<=0:
            self.enemy = None
            q.say("Clover patched you up. Press {E} to retry at full health.")

    def overlay(self,canvas,buttons):
        if self.page == "tasks":
            task_board(canvas,self,TASKS,buttons)
        else:
            duel(canvas,self,buttons,getattr(self.preferences,"density",1))
