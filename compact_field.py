"""The field keeps a clear path between the player's thumbs in either orientation."""
import pygame as pg

import chapter_ui as ui
from chapter_ui import INK, LINE, GOLD, MINT, MUTED
from realm_data import NAMES, COLORS
from responsive import cover


def draw_world(panel,game,field,box):
    """Follow Pip even at map edges, where the normal camera stops scrolling."""
    q = game.q
    if q.patrol.level!=1:
        feet = q.region.pos-q.region.camera
    elif q.travel.place:
        feet = q.travel.pos
    else:
        feet = pg.Vector2(game.village.project(q.pos)[:2])
    crop = cover(field,panel.surface.subsurface(box),feet-(0,24),q.prefs.scale)
    return box.y+(feet.y-crop.y)*box.h/crop.h


def _message(q):
    """Use the controls shown on this screen even after an orientation change."""
    n = q.patrol.level
    labels = dict(q.prefs.keys,E="Interact",I="Bag",J="Journal" if n==1 else "Map",
                  L="Resume" if n==1 else "Home")
    message = q.message_template.format_map(labels)
    if message.startswith("Welcome back, Pip!"):
        return f"Welcome back, Pip! Open the {labels['J']} to save."
    return (message.replace("Press ","Tap ").replace("F1","Realms")
            .replace("F9 restores this checkpoint.",f"Open the {labels['J']} to load."))


def _header(panel,q,height):
    n = q.patrol.level
    c = COLORS[n-1]
    place = q.travel.place if n==1 else None
    count,total = (len(q.done),4) if n==1 else (len(q.region.lit),3)
    width = 246 if panel.tall else 310
    cy = height//2
    ui.diamond(panel.surface,36,cy,23,c)
    ui.diamond(panel.surface,36,cy,20,INK)
    panel.label((18,cy-18,36,36),n,color=c,style="title")
    panel.label((70,cy-23,width-80,36),place or NAMES[n-1],size=24,style="title",align="left")
    ui.progress(panel.surface,70,cy+15,count,total,c,width-80)
    panel.bind((0,0,width,height),q.prefs.keys["J"])
    if panel.tall:
        panel.label((width,cy-29,186,29),f"{q.travel.coins} crowns",color=GOLD,size=21)
        panel.label((width,cy,186,29),f"Foes   {len(q.patrol.defeated)}/4",color=MUTED,size=19)
    else:
        panel.label((width,0,180,height),f"{q.travel.coins} crowns",color=GOLD)
        panel.label((width+180,0,140,height),f"Foes   {len(q.patrol.defeated)}/4",color=MUTED)
        panel.button((640,7,142,height-15),"Save","F5")
    panel.button((panel.w-162,7,150,height-15),"Menu","Esc")


def _guide(panel,q,people,bar):
    n = q.patrol.level
    c = COLORS[n-1]
    hint,title,dest = ui.guidance(q,people)
    area = bar.inflate(-22,0)
    if dest is not None:
        pos = q.pos if n==1 else q.region.pos
        ui.compass_arrow(panel.surface,(area.x+29,area.centery),pg.Vector2(dest)-pos,c)
        area.x += 72
        area.w -= 72
    if len(q.done)==4:
        panel.button((area.right-146,area.y+5,146,area.h-12),
                     "Resume" if n==1 else "Home",q.prefs.keys["L"],accent=c)
        area.w -= 156
    if dest is not None and n!=2:
        panel.button((area.right-115,area.y+5,115,area.h-12),"Track","Tab")
        area.w -= 128
    y = area.centery
    panel.label((area.x,y-30,area.w,27),hint.upper(),color=c,size=18,align="left")
    panel.label((area.x,y-4,area.w,34),title,style="title",size=24,align="left")


def _actions(panel,q,foes,boxes):
    keys = q.prefs.keys
    action = ui.field_action(q,foes)
    interact,journal,realms,bag,maths = map(pg.Rect,boxes)
    panel.button(journal,"Journal" if q.patrol.level==1 else "Map",keys["J"])
    panel.button(realms,"Realms","F1")
    panel.button(bag,"Bag",keys["I"])
    panel.button(maths,"Maths",keys["M"])
    ui.plate(panel.surface,*interact,GOLD if action else ui.LINE,"#443447" if action else ui.PANEL)
    panel.label(interact.inflate(-10,-6),action or "Interact",size=25,
                lines=2,color=GOLD if action else MINT)
    panel.bind(interact,keys["E"])


def draw(panel,game,field,stick,people,foes):
    s,w,h = panel.surface,panel.w,panel.h
    s.fill(INK)
    q = game.q
    if h<600:
        # Short landscape screens put the walk and action controls on side rails.
        head = 66
        side = 174
        guide = pg.Rect(side,h-68,w-2*side,68)
        world = pg.Rect(side,head,guide.w,guide.y-head)
        step = (h-head-18)//4
        x = w-side+10
        boxes = [(x,h-14-step,side-20,step), (10,h-14-step,side-20,step)]
        boxes += [(x,h-14-k*step,side-20,step-10) for k in (4,3,2)]
        stick.draw(s,(side//2,(head+h-step-14)//2),76)
    else:
        # Same arrangement on tall phones, square windows and tablets.
        head = min(96,h//9)
        dock = min(340,max(208,h//3))
        top = h-dock
        guide = pg.Rect(0,top-min(96,h//9),w,min(96,h//9))
        world = pg.Rect(0,head,w,guide.y-head)
        left = min(w*2//5,dock+22)
        stick.draw(s,(left//2,top+dock//2),min(left,dock)//2-14)
        step = (dock-16)//3
        col = (w-left-4)//2
        boxes = [(left,top+8,col*2-10,step-8)]
        boxes += [(left+i%2*col,top+8+(1+i//2)*step,col-10,step-10) for i in range(4)]

    _header(panel,q,head)
    _actions(panel,q,foes,boxes)
    _guide(panel,q,people,guide)
    # Reserve space for speech where possible. The camera never jumps as a
    # message appears or fades, and none of the controls move under a finger.
    extra = min(96,max(0,world.h-round(world.w*9/16)))
    if extra>=60:
        world.h -= extra
        message = pg.Rect(world.x,world.bottom,world.w,extra)
    else:
        message = pg.Rect(world.x+8,world.y+6,world.w-16,60)
    feet_y = draw_world(panel,game,field,world)
    pg.draw.rect(s,LINE,world,2)
    if q.timer>0:
        if extra<60:
            if feet_y<world.centery:
                message.bottom = world.bottom-8
            ui.plate(s,*message)
        panel.label(message.inflate(-18,-6),_message(q),size=21,color=GOLD,lines=2)
    elif extra>=60:
        panel.label(message,"Drag to walk     /     Tap Interact when nearby",color=MUTED,size=20)
