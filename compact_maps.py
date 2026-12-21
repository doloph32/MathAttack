"""Touch layouts for the atlas, journal and chapter dialogs."""
import pygame as pg

import chapter_ui as ui
from chapter_ui import GOLD, INK, LINE, MINT, MUTED, PANEL, PAPER, RED
from realm_data import COLORS, ENDINGS, NAMES, TITLES
from realms import cleared, unlocked
from responsive import cover, grid


def atlas(panel, q, chosen):
    s,w,h = panel.surface,panel.w,panel.h
    available = unlocked(q)
    won = sum(cleared(q,n) for n in range(1,9))
    panel.label((24,15,w-255,52),"The Eight Realms",style="title",size=34,align="left")
    panel.label((w-217,13,192,34),f"{won} / 8  COMPLETE",size=20,color=GOLD)
    ui.progress(s,w-217,52,won,8,GOLD,192)
    footer = 156 if panel.tall else 108
    area = pg.Rect(22,80,w-44,h-80-footer)
    for n,r in enumerate(grid(area,8,2 if panel.tall else 4,12),1):
        locked = n>available
        color = MUTED if locked else COLORS[n-1]
        active = chosen==n
        panel.bind(r,("realm",n))
        ui.plate(s,*r,GOLD if active else LINE,PANEL if active else INK)
        if active:
            pg.draw.rect(s,GOLD,r.inflate(4,4),3,11)
        caption = 69 if r.h>=138 else 37
        frame = pg.Rect(r.x+5,r.y+5,r.w-10,r.h-caption-5)
        cover(ui.panorama(n),s.subsurface(frame),scale=pg.transform.smoothscale)
        if locked:
            shade = pg.Surface(frame.size)
            shade.fill(INK)
            shade.set_alpha(135)
            s.blit(shade,frame)
        status = ("Here" if q.patrol.level==n else "Locked" if locked else
                  "Cleared" if cleared(q,n) else "Open")
        tag = pg.Rect(frame.x+4,frame.y+4,90,26)
        pg.draw.rect(s,INK,tag,border_radius=6)
        panel.label(tag,status,color=color,size=17)
        panel.label((r.x+8,frame.bottom,r.w-16,36),f"{n}   {NAMES[n-1]}",
                    style="title",color=color if active else MUTED if locked else PAPER)
        if caption>37:
            panel.label((r.x+8,r.bottom-34,r.w-16,28),TITLES[n-1],color=color,size=18)
    button_h = 65 if panel.tall else 50
    bottom = pg.Rect(22,h-18-button_h,w-44,button_h)
    description = ui.atlas_description(q,chosen)
    lines = description.split("    /    ") if panel.tall else [description]
    for row,text in zip(grid(pg.Rect(22,area.bottom+4,w-44,bottom.y-area.bottom-8),
                             len(lines),1,0),lines):
        panel.label(row,text,size=21,color=COLORS[chosen-1],lines=2)
    back,travel = grid(bottom,2,2)
    panel.button(back,"Back","Esc")
    panel.button(travel,"Travel" if chosen<=available else "Locked","Enter",
                 active=True,enabled=chosen<=available)


def quests(panel, q, people, groups, area):
    for i,r in enumerate(grid(area,len(people),1)):
        name,_,_,title,hint,_ = people[i]
        total = len(groups[i])
        count = total-len(q.missing(i))
        if i in q.done:
            hint = f"Completed with {name}."
        elif count==total:
            hint = f"Return to {name}."
        else:
            hint = hint.format(E="Interact")
        selected = q.focus==i
        panel.bind(r,("focus",i))
        ui.plate(panel.surface,*r,GOLD if selected else LINE,PANEL if selected else INK)
        sprite = ui.npc(i)
        sprite = pg.transform.scale_by(sprite,min(2.5,(r.h-14)/sprite.get_height()))
        panel.surface.blit(sprite,sprite.get_rect(center=(r.x+43,r.centery)))
        roomy = r.h>=145
        y = r.centery-57 if roomy else r.centery-min(46,r.h//2-5)
        panel.label((r.x+86,y,r.w-200,34),title,style="title",size=24,
                    align="left",color=GOLD if selected else PAPER)
        panel.label((r.right-110,y,100,34),"Done" if i in q.done else f"{count} / {total}",
                    size=20,color=MINT if i in q.done else GOLD)
        panel.label((r.x+86,y+34,r.w-100,min(58,r.bottom-y-38)),hint,
                    style="body",align="left",size=23 if roomy else 21,color=MUTED,lines=2)
        if roomy:
            ui.progress(panel.surface,r.x+86,y+103,count,total,MINT if i in q.done else GOLD,r.w-110)


def map_page(panel, q, area):
    n = q.patrol.level
    if panel.tall or area.h>=500:
        # Give the route the full width on phones and nearly square windows.
        # Use additional height for the objectives once the map is at full size.
        map_h = round(area.w*(.4 if n==2 else .548))
        height = max(126,area.h-map_h-48)
        columns = 1 if panel.tall and height>=340 else 2
        sites = pg.Rect(area.x,area.bottom-height,area.w,height)
        image = pg.Rect(area.x,area.y,area.w,area.h-height-48)
    else:
        columns = 1
        sites = pg.Rect(area.right-302,area.y,302,area.h)
        image = pg.Rect(area.x,area.y,area.w-316,area.h-36)
    bounds = ui.realm_map(panel.surface,q,image)
    gate = "Gate open" if len(q.region.lit)==3 else "Gate sealed"
    panel.label((image.x,bounds.bottom,image.w,36),
                f"Ring   Pip     /     ×   Enemy     /     !   Guide     /     Gold   Chest     /     {gate}",
                size=17,color=MUTED)
    for i,r in enumerate(grid(sites,4,columns)):
        title,status,color = ui.landmark(q,i)
        if n!=2 and i<3 and i not in q.region.lit:
            panel.bind(r,("track",i))
        tracked = getattr(q.region,"tracked",None)==i
        ui.plate(panel.surface,*r,GOLD if tracked else LINE,PANEL if tracked else INK)
        row = min(r.h//2-1,34)
        panel.label((r.x+6,r.centery-row,r.w-12,row),title,style="title",color=color)
        panel.label((r.x+6,r.centery,r.w-12,row),status,size=19,color=MUTED)


def journal(panel, q, people, groups):
    w,h = panel.w,panel.h
    p,r = q.patrol,q.region
    n = p.level
    if n==1:
        stats = f"Quests   {len(q.done)} / 4       Maths   {p.solved} / 3"
    else:
        stats = f"{len(r.treasures)} / 3 chests     {len(r.lit)} / 3 seals     {len(p.defeated)} / 4 foes"
    panel.label((25,12,w-198,38),f"{n}   {NAMES[n-1]}",style="title",size=30,align="left")
    panel.label((25,50,w-198,28),stats,size=19,align="left",color=COLORS[n-1])
    panel.button((w-160,17,138,58),"Close",q.prefs.keys["J"],active=True)
    sound = "Chimes on" if q.prefs.values["chimes"] else "Chimes off"
    actions = [("Realms","F1"),(sound,"F2"),("Save","F5"),("Load","F9"),("Restart","R")]
    if n!=2:
        actions.insert(1,("Track","Tab"))
    footer = min(h//5,156) if panel.tall else min(h//8,74)
    bar = pg.Rect(22,h-footer-18,w-44,footer)
    for rect,(label,key) in zip(grid(bar,len(actions),3 if panel.tall else len(actions)),actions):
        panel.button(rect,label,key,accent=RED if key=="R" else PAPER)
    area = pg.Rect(22,90,w-44,bar.y-105)
    if n==1:
        quests(panel,q,people,groups,area)
    else:
        map_page(panel,q,area)


def confirmation(panel, mode):
    restart = mode=="restart"
    title = "Restart all eight levels?" if restart else "Load the last save?"
    message = ("Starting over replaces your saved adventure." if restart
               else "Progress since your last save will be lost.")
    card = pg.Rect(0,0,min(700,panel.w-48),295)
    card.center = panel.surface.get_rect().center
    ui.plate(panel.surface,*card,GOLD)
    area = card.inflate(-48,-48)
    panel.label((area.x,area.y,area.w,66),title,size=33,style="title")
    panel.label((area.x,area.y+74,area.w,70),message,style="body",size=23,color=MUTED,lines=2)
    cancel,confirm = grid(pg.Rect(area.x,area.bottom-68,area.w,68),2,2)
    panel.button(cancel,"Cancel","Esc",active=True)
    panel.button(confirm,"Restart" if restart else "Load","Enter",accent=RED)


def ending(panel, game):
    chapter = game.ending
    c = COLORS[chapter-1]
    s = panel.surface
    card = pg.Rect(0,0,min(810,panel.w-32),min(750,panel.h-32))
    card.center = s.get_rect().center
    ui.plate(s,*card,c)
    art = pg.Rect(card.x+7,card.y+7,card.w-14,card.h//4)
    cover(ui.panorama(chapter),s.subsurface(art),scale=pg.transform.smoothscale)
    s.fill(c,(art.x,art.bottom,art.w,2))
    area = card.inflate(-40,-40)
    bar_h = min(75,card.h//7)
    bar = pg.Rect(area.x,area.bottom-bar_h,area.w,bar_h)
    y = art.bottom+7
    line = (bar.y-y-8)//8
    label = "ALL EIGHT REALMS COMPLETE" if chapter==8 else f"LEVEL {chapter}   /   COMPLETE"
    title,first,second = ENDINGS[chapter-1]
    panel.label((area.x,y,area.w,line),label,color=c,size=19)
    panel.label((area.x,y+line,area.w,2*line),title,size=36,style="title")
    for i,text in enumerate((first,second)):
        panel.label((area.x,y+(3+i*2)*line,area.w,2*line),text,size=22,style="body",lines=2)
    panel.label((area.x,y+7*line,area.w,line),game.error or "Progress saved",color=c,size=19)
    stay,travel = grid(bar,2,2)
    panel.button(stay,"Stay here","Enter")
    panel.button(travel,"Travel to "+NAMES[chapter%8],game.prefs.keys["L"],active=True)


def draw(panel, game, people, groups):
    if game.atlas or game.journal:
        ui.plate(panel.surface,8,6,panel.w-16,panel.h-15)
    if game.atlas:
        atlas(panel,game.q,game.atlas)
    elif game.ending:
        ending(panel,game)
    elif game.confirm:
        confirmation(panel,game.confirm)
    else:
        journal(panel,game.q,people,groups)
