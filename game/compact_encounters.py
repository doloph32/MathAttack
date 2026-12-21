"""Touch layouts for the modal screens that interrupt exploration."""
import pygame as pg

import chapter_ui as ui
from battle_art import battle_scene
from chapter_ui import GOLD, INK, LINE, MINT, MUTED, PANEL, PAPER, RED
from frostfall import LOCKS, NAMES as WINTER_NAMES
from patrol import TASKS
from realm_data import COLORS
from responsive import grid
from shop_ui import paint_item
from travel import GOODS, STOCK


def _panes(panel):
    # Keep the controls below the content on a phone, beside it in landscape.
    card = pg.Rect(0,0,panel.w-24,min(panel.h-24,820 if panel.tall else 540))
    card.center = panel.surface.get_rect().center
    ui.plate(panel.surface,*card,GOLD)
    main = card.inflate(-28,-28)
    if panel.tall:
        height = max(208,round(main.h*.38))
        controls = pg.Rect(main.x,main.bottom-height,main.w,height)
        main.h -= height+14
    else:
        controls = pg.Rect(main.right-432,main.y,432,main.h)
        main.w -= controls.w+18
    return main,controls


def _buttons(panel, rect, actions):
    for box,(caption,action,color) in zip(grid(rect,len(actions),len(actions)),actions):
        panel.button(box,caption,action,accent=color,size=23)


def _input(panel, rect, mode="number", *, spell=False, lit=None, task=None):
    """Fit a phone keypad in a side pane, or use two rows below a question."""
    pad = rect.copy()
    pad.h -= min(84,rect.h//3)+6
    footer = pg.Rect(rect.x,pad.bottom+10,rect.w,rect.bottom-pad.bottom-10)
    actions = [("Retreat" if spell else "Leave","Esc",MUTED)]
    submit = "Cast" if spell else "Submit"
    if mode=="echo":
        for i,(box,color) in enumerate(zip(grid(pad,4,4),(MINT,GOLD,RED,"#cab3ff")),1):
            ui.plate(panel.surface,*box,color,color if lit==i else PANEL)
            panel.label(box,str(i),size=36,color=INK if lit==i else color)
            panel.bind(box,str(i))
        actions.append(("Replay","Space",GOLD))
    elif mode=="heat":
        _,_,up,down = task
        _buttons(panel,pad,[(f"Cool by {down}","Left",MINT),(f"Heat by {up}","Right",RED)])
    elif panel.tall:
        for box,digit in zip(grid(pad,10,5),"1234567890"):
            panel.button(box,digit,digit,size=29)
    else:
        boxes = grid(pad,12,3)
        for box,digit in zip(boxes,"123456789"):
            panel.button(box,digit,digit,size=29)
        panel.button(boxes[9],"Edit","Backspace")
        panel.button(boxes[10],"0","0",size=29)
        panel.button(boxes[11],submit,"Enter",accent=MINT,active=True)
        _buttons(panel,footer,actions)
        return
    actions.append(("Reset" if mode=="heat" else "Edit","Backspace",PAPER))
    actions.append((submit,"Enter",MINT))
    _buttons(panel,footer,actions)


def _puzzle(panel, q, main, controls):
    p,r = q.patrol,q.region
    lit = None
    if p.page=="tasks":
        solved = p.solved
        banner = "Village maths"
        mode = "number"
        entry = p.answer
        task = TASKS[solved] if solved<len(TASKS) else None
        tip = p.note
        accent = MINT
    else:
        winter = p.level==2
        solved = len(r.lit)
        banner = (WINTER_NAMES if winter else r.names)[r.lock]
        mode = "number" if winter else r.mode
        entry = r.entry
        task = LOCKS[r.lock] if winter else r.puzzle
        accent = COLORS[p.level-1]
        if mode=="number":
            tip = task[3] if r.hint else "You can try again without a penalty."
        elif mode=="echo":
            lit = r.echo_step(q)
            tip = "Try this order     "+"  ".join(task[1]) if r.hint else "Replay to hear the notes again."
        else:
            tip = "Go past the target, then cool down." if r.hint else "Match the target exactly."

    x,y,w,h = main
    panel.label((x,y,w,36),f"{banner}    /    {solved} of 3",color=accent)
    ui.progress(panel.surface,x,y+44,solved,3,accent,w)
    if task is None:
        panel.label((x,y+h//4,w,62),"Village scholar",style="title",size=35,color=GOLD)
        panel.label((x,y+h//2,w,44),"All three requests complete!",size=26)
        panel.label((x,y+h*2//3,w,52),"+30 crowns    /    +12 maximum HP",color=MINT)
        paint_item(panel.surface,"Star charm",controls.centerx,controls.centery-38,3)
        panel.button((controls.x,controls.bottom-64,controls.w,64),"Return","Esc")
        return
    panel.label((x,y+54,w,53),task[0],style="title",size=30,color=GOLD)
    answer = pg.Rect(x,main.bottom-136,w,64)
    ui.plate(panel.surface,*answer,LINE,PANEL)
    prompt = pg.Rect(x,y+107,w,h-249)
    if mode=="heat":
        target = task[1]
        panel.label(prompt,f"Heat  {r.heat}    /    Target  {target}",size=26)
        bar = answer.inflate(-40,-48)
        pg.draw.rect(panel.surface,LINE,bar,border_radius=5)
        pg.draw.rect(panel.surface,RED,(*bar.topleft,bar.w*r.heat//40,bar.h),border_radius=5)
        panel.surface.fill(GOLD,(bar.x+bar.w*target//40-2,bar.y-10,4,bar.h+20))
    else:
        question = "Repeat the notes in the order they flash." if mode=="echo" else task[1]
        panel.label(prompt,question,size=24,lines=3)
        value = "  ".join(entry) if mode=="echo" else entry
        panel.label(answer,value+"_",size=30,style="title",color=accent)
    panel.label((x,answer.bottom+6,w,64),tip,color=accent,size=21,lines=2)
    _input(panel,controls,mode,lit=lit,task=task)


def _battle(panel, q, main, controls):
    p = q.patrol
    _,name,total,_,_ = p.roster[p.enemy]
    x,y,w,h = main
    stats = [("Pip",p.hp,p.maximum,MINT),(name,p.foe,total,RED)]
    for box,(title,hp,limit,color) in zip(grid(pg.Rect(x,y,w,48),2,2,20),stats):
        panel.label((box.x,y,box.w,32),f"{title}    {hp}/{limit} HP",size=21,color=color)
        bar = pg.Rect(box.x,y+36,box.w,9)
        pg.draw.rect(panel.surface,LINE,bar,border_radius=4)
        pg.draw.rect(panel.surface,color,(*bar.topleft,bar.w*hp//limit,bar.h),border_radius=4)

    scene = battle_scene(p,q.prefs.density)
    frame = scene.get_rect().fit(pg.Rect(x,y+54,w,h-172))
    panel.surface.blit(pg.transform.scale(scene,frame.size),frame)
    phase = "Phase II" if p.enraged else f"Level {p.level}"
    attack = "Heavy strike" if p.heavy else "Next strike"
    panel.label((x,main.bottom-118,w,40),f"{phase}    /    Turn {p.turn}    /    {attack}   {p.incoming}",
                size=21,color=RED if p.heavy else GOLD)

    if p.page=="spell":
        panel.label((x,main.bottom-80,w,42),p.prompt+"  =  "+p.answer+"_",style="title",size=28,color=MINT)
        panel.label((x,main.bottom-38,w,32),f"Deal {p.rune} damage. A miss costs one turn.",size=20)
        _input(panel,controls,spell=True)
        return

    panel.label((x,main.bottom-78,w,76),p.note,size=20,lines=3)
    choices = [("Slash",f"{p.slash} damage",PAPER),
               ("Math rune",f"{p.rune} if correct","#acf9ff"),
               ("Guard",f"Block and deal {p.counter}" if p.counter else "Block damage",GOLD),
               (f"Potion  ×{p.potions}",f"Heal up to {p.heal} HP" if p.potions else "None left",MINT)]
    area = controls.copy()
    area.h -= 70
    for i,(box,(title,detail,color)) in enumerate(zip(grid(area,4,2),choices),1):
        ui.plate(panel.surface,*box,GOLD if i==3 and p.heavy else LINE,PANEL)
        panel.label((box.x+5,box.centery-29,box.w-10,32),title,size=23,style="title",color=color)
        panel.label((box.x+5,box.centery+2,box.w-10,28),detail,size=19,color=MUTED)
        panel.bind(box,str(i))
    panel.button((controls.x,controls.bottom-60,controls.w,60),"Retreat","Esc",accent=MUTED)


def _satchel(panel, q, main, controls):
    tr = q.travel
    shop = tr.menu=="Shop"
    rows = STOCK[tr.place] if shop else list(tr.bag)
    x,y,w,h = main
    panel.label((x,y,w,40),tr.place if shop else "Pip's satchel",style="title",size=30)
    panel.label((x,y+40,w,34),f"{tr.coins} crowns",color=GOLD)
    area = pg.Rect(x,y+84,w,h-84)
    offer = "Buy" if shop else ""
    available = True
    if rows:
        cols = 1 if len(rows)<=3 else 2
        count = (len(rows)+cols-1)//cols
        if area.h>144*count:
            area.inflate_ip(0,144*count-area.h)
        boxes = grid(area,len(rows),cols)
        for i,(box,item) in enumerate(zip(boxes,rows)):
            cost,_,stack = GOODS[item]
            qty = tr.bag.get(item,0)
            selected = i==tr.cursor
            ui.plate(panel.surface,*box,GOLD if selected else LINE,"#293354" if selected else PANEL)
            wide = cols==1
            icon_x = box.x+(box.w//4 if wide else 35)
            paint_item(panel.surface,item,icon_x,box.centery,min(2.4,(box.h-16)/40) if wide else 1.25)
            left = icon_x+(57 if wide else 33)
            info = f"{cost} crowns" if shop else f"× {qty}" if stack else "Equipped"
            panel.label((left,box.centery-28,box.right-left-8,30),item,size=22,
                        color=GOLD if selected else PAPER,align="left")
            panel.label((left,box.centery+2,box.right-left-8,27),info,size=19,color=MUTED,align="left")
            panel.bind(box,("item",i))
        item = rows[tr.cursor]
        cost,description,stack = GOODS[item]
        if item=="Honey loaf":
            description = "+12 HP next battle after eating"
        elif item=="Red potion":
            description = f"Heal up to {36+6*q.patrol.rank} HP after both free potions"
        if shop:
            delta = tr.coins-cost
            if not stack and item in tr.bag:
                status = "Already equipped"
                available = False
            elif delta<0:
                status = f"Need {-delta} more crowns"
                available = False
            else:
                offer = f"Buy for {cost}"
                status = f"{delta} crowns left after purchase"
        elif item=="Honey loaf" and not tr.fed:
            offer,status = "Eat","Eat before battle to gain health."
        else:
            status = "Use in battle" if stack else "Equipped automatically"
        if stack and shop:
            status = f"{tr.bag.get(item,0)} in bag    /    "+status
    else:
        item = ""
        description = "Visit a cottage in Briarbell to buy supplies."
        status = "Gear equips automatically."
        paint_item(panel.surface,item,area.centerx,area.centery,3)

    x,y,w,h = controls
    if h>=306 and item:
        paint_item(panel.surface,item,controls.centerx,y+(h-202)//2,min(3,(h-218)/40))
        y += h-202
    else:
        y += (h-202)//2
    panel.label((x,y,w,39),item or "An empty satchel",style="title",size=26,color=GOLD)
    panel.label((x,y+40,w,46),description,size=21,lines=2)
    note = tr.note or ("Well fed! +12 HP next battle." if tr.fed and not shop else status)
    panel.label((x,y+88,w,44),note,size=19,color=RED if note.startswith("Need") else MINT,lines=2)
    footer = pg.Rect(x,controls.bottom-60,w,60)
    if offer:
        footer,buy = grid(footer,2,2)
        panel.button(buy,offer,"Enter",accent=MINT,active=available,enabled=available)
    panel.button(footer,"Close","Esc",accent=MUTED)


def draw(panel, game):
    q = game.q
    main,controls = _panes(panel)
    if q.patrol.enemy is not None:
        _battle(panel,q,main,controls)
    elif q.travel.menu:
        _satchel(panel,q,main,controls)
    else:
        _puzzle(panel,q,main,controls)
