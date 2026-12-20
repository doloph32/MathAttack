"""Merchant and inventory panels with hand-drawn equipment sprites."""
from functools import lru_cache
from math import sin, cos, pi
import pygame as pg

from chapter_ui import text, font, diamond, plate, INK, GOLD, MINT, PAPER, MUTED, LINE

LEATHER = "#814132"
TRIM = "#d9873a"
STEEL = "#819bc1"
ROSE = "#ff8877"
TYPE = {"Steel sword":"Weapon", "Chain vest":"Armour", "Trail boots":"Footwear",
        "Star charm":"Trinket", "Red potion":"Medicine", "Honey loaf":"Food"}


@lru_cache(maxsize=8)
def sprite(name):
    s = pg.Surface((40,40), pg.SRCALPHA)
    def box(color, x,y,w,h):
        s.fill(color,(x,y,w,h))
    def poly(color,*points):
        pg.draw.polygon(s,color,points)
    def oval(color,x,y,w,h):
        pg.draw.ellipse(s,color,(x,y,w,h))
    if name=="Steel sword":
        poly(STEEL,(10,24),(29,5),(37,3),(35,11),(16,30))
        poly("#e1f6ff",(10,24),(29,5),(37,3),(13,27))
        pg.draw.line(s,"#4a5788",(15,26),(31,10),1)
        pg.draw.line(s,LEATHER,(13,26),(5,34),4)
        for j in range(3):
            pg.draw.line(s,TRIM,(6+2*j,31-2*j),(9+2*j,34-2*j),1)
        pg.draw.line(s,TRIM,(4,19),(20,35),3)
        pg.draw.line(s,GOLD,(5,18),(21,34),2)
        diamond(s,13,26,5,GOLD)
        diamond(s,13,26,3,"#e03458")
        diamond(s,5,34,4,GOLD)
    elif name=="Chain vest":
        poly(STEEL,(4,8),(14,4),(20,9),(26,4),(36,8),(39,18),
             (32,21),(32,35),(8,35),(8,21),(1,18))
        for y in range(12,32,4):
            for x in range(10,31,4):
                diamond(s,x,y,2,"#536594")
                box("#e1f4ff",x-1,y-1,2,1)
        for x in (3,27):
            box("#b3cde6",x,10,10,5)
            box(GOLD,x,14,10,2)
        poly(INK,(13,4),(20,7),(27,4),(20,14))
        pg.draw.lines(s,GOLD,False,((13,5),(20,14),(27,5)),2)
        box(LEATHER,8,25,24,5)
        box(GOLD,17,24,6,7)
        box(TRIM,18,26,4,3)
        box(GOLD,8,34,24,2)
    elif name=="Honey loaf":
        oval("#a94924",1,10,38,24)
        oval(TRIM,1,7,38,24)
        oval("#ffbe50",3,8,33,18)
        for x in (10,18,26):
            pg.draw.line(s,"#bb622b",(x+2,11),(x-2,18),3)
            pg.draw.line(s,"#ffea9c",(x+4,11),(x,18),2)
        for x,y in ((6,21),(11,24),(26,22),(29,21),(18,23)):
            box(PAPER,x,y,2,1)
    elif name=="Trail boots":
        for x,y in ((3,4),(16,9)):
            box(LEATHER,x+1,y,13,24)
            box("#d4703d",x+4,y+4,9,15)
            oval(LEATHER,x+5,y+14,16,11)
            box(TRIM,x,y,15,5)
            box(GOLD,x,y,15,2)
            box("#502d31",x+1,y+22,20,4)
            box(GOLD,x+1,y+22,20,1)
            for h in (8,12,16):
                box("#603035",x+3,y+h,11,2)
                box(GOLD,x+10,y+h,4,2)
    elif name=="Red potion":
        oval("#a8def2",6,11,28,27)
        box("#a8def2",14,7,12,10)
        oval("#9d1944",8,15,24,21)
        oval("#ee3a5b",9,15,22,17)
        oval("#ffb7a4",10,16,20,4)
        box(TRIM,15,2,10,6)
        box(GOLD,12,7,16,4)
        box(PAPER,19,21,3,9)
        box(PAPER,16,24,9,3)
        box(PAPER,11,19,2,4)
        box(PAPER,13,16,2,2)
    elif name=="Star charm":
        pg.draw.arc(s,TRIM,(6,-12,27,25),pi,2*pi,2)
        for r,c in ((17,TRIM),(15,GOLD),(10,PAPER)):
            poly(c,*[(20+round(sin(pi*n/5)*r*(.5 if n%2 else 1)),
                       23-round(cos(pi*n/5)*r*(.5 if n%2 else 1))) for n in range(10)])
        diamond(s,20,23,6,"#408388")
        diamond(s,20,22,4,MINT)
        diamond(s,21,20,2,PAPER)
    else:
        box(LEATHER,6,11,28,25)
        box(TRIM,4,9,32,14)
        pg.draw.rect(s,GOLD,(11,3,18,12),3,4)
        box(GOLD,17,19,6,8)
    return s


def paint_item(s,name,x,y,scale=1):
    art = sprite(name)
    if scale!=1:
        art = pg.transform.scale_by(art,scale)
    s.blit(art,art.get_rect(center=(x,y)))


def keyguide(s,x,k,action,buttons):
    if k in ("Enter","Esc"):
        buttons.append((pg.Rect(x,552,153,57),k))
    width = max(39,font(16,"bold").size(k)[0]+20)
    plate(s,x,561,width,33,LINE,"#253455")
    text(s,k,x+width//2,566,16,PAPER,"bold",True)
    text(s,action,x+width+13,565,17,MUTED,"bold")


def draw(s,q,goods,stock,buttons):
    tr = q.travel
    shop = tr.menu=="Shop"
    rows = stock[tr.place] if shop else list(tr.bag)
    plate(s,90,49,1020,575,"#bda581")
    text(s,"BRIARBELL    /    MERCHANT" if shop else "ADVENTURE    /    INVENTORY",134,74,15,GOLD,"bold")
    text(s,tr.place if shop else "Pip's satchel",134,96,33,PAPER,"title")
    plate(s,849,84,221,50,LINE,"#202b48")
    pg.draw.circle(s,TRIM,(878,109),13)
    pg.draw.circle(s,GOLD,(878,107),11)
    diamond(s,878,107,6,"#b45c29")
    text(s,f"{tr.coins} crowns",907,94,21,GOLD,"bold")
    s.fill(LINE,(130,149,940,1))
    for i,item in enumerate(rows):
        cost,_,stack = goods[item]
        selected = tr.cursor==i
        qty = tr.bag.get(item,0)
        y = 167+i*(103 if shop else 55)
        h = 92 if shop else 48
        buttons.append((pg.Rect(131,y,451,h),("item",i)))
        if selected:
            plate(s,131,y,451,h,GOLD,"#293354")
            diamond(s,118,y+h//2,6,GOLD)
        else:
            pg.draw.rect(s,"#1e2641",(131,y,451,h),border_radius=8)
        paint_item(s,item,184 if shop else 166,y+h//2,1.5 if shop else 1)
        text(s,item,236 if shop else 207,y+(14 if shop else 10),20 if shop else 19,GOLD if selected else PAPER,"bold")
        if shop:
            status = "Equipped" if qty and not stack else f"{qty} in bag"
            text(s,status,236,y+48,16,MINT if qty else MUTED,"bold")
        hint = f"{cost} crowns" if shop else f"× {qty}" if stack else "Equipped"
        color = ROSE if shop and cost>tr.coins and not (qty and not stack) else GOLD if shop else MINT
        text(s,hint,497,y+h//2-12,17,color,"bold",True)
    if shop:
        text(s,"Purchase summary",140,405,18,MUTED,"bold")
        chosen = rows[tr.cursor]
        price,_,stack = goods[chosen]
        have = chosen in tr.bag and not stack
        delta = tr.coins - price
        after = "Already equipped" if have else f"{delta} crowns left" if delta>=0 else f"Need {-delta} more crowns"
        text(s,after,140,435,23,MINT if have or delta>=0 else ROSE,"title")
    if not rows:
        text(s,"An empty satchel",133,236,25,PAPER,"title")
        text(s,"Visit a cottage in Briarbell to buy gear,",133,292,19,MUTED)
        text(s,"food and medicine with your crowns.",133,320,19,MUTED)
    plate(s,612,167,457,323,LINE,"#19223d")
    item = rows[tr.cursor] if rows else ""
    for r,c in ((75,"#2b385a"),(66,"#263252")):
        pg.draw.circle(s,c,(840,259),r)
    for x,y in ((741,252),(921,209),(930,305),(770,204)):
        diamond(s,x,y,4,GOLD)
    paint_item(s,item,840,259,3)
    text(s,TYPE.get(item,"Bag").upper(),840,347,14,MINT,"bold",True)
    text(s,item or "Pip's satchel",840,371,25,PAPER,"title",True)
    if item:
        _,desc,stack = goods[item]
        if item=="Honey loaf":
            desc = "+12 HP in the next battle after eating"
        elif item=="Red potion":
            heal = 36 + 6*max(0, q.patrol.level-2)
            desc = f"Up to {heal} HP after both free potions"
        text(s,desc,840,414,18,PAPER,"body",True)
        status = f"{tr.bag.get(item,0)} in bag" if stack else "Equipped" if item in tr.bag else "Equips on purchase"
        text(s,status,840,449,17,MINT,"bold",True)
    else:
        text(s,"Gear equips automatically.",840,420,17,MUTED,"bold",True)
    guide = "Equipped gear takes effect automatically."
    if item=="Honey loaf":
        guide = "Eat one before battle for extra health."
    if item=="Red potion":
        guide = "Press 4 during battle to drink a potion."
    note = tr.note or ("Well fed! +12 HP in your next battle." if tr.fed else guide)
    text(s,note,132,509,18,ROSE if note.startswith("You need") else MINT,"bold")
    s.fill(LINE,(130,545,940,1))
    if rows:
        keyguide(s,132,"↑ ↓","Choose",buttons)
        if shop and not have and delta>=0:
            keyguide(s,330,"Enter","Buy",buttons)
        elif item=="Honey loaf" and not tr.fed:
            keyguide(s,330,"Enter","Eat",buttons)
    keyguide(s,929,"Esc","Close",buttons)


