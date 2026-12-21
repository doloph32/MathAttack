"""Field HUD, illustrated map and chapter cards. Coordinates use the 1200x675 canvas."""
from functools import lru_cache
import math
from pathlib import Path
import sys
import pygame as pg
import hd

from frostfall import BEACONS, GUIDE, CHESTS, LOCKS, NAMES as WINTER_NAMES, route
from realm_data import NAMES, COLORS, GUIDES, ENEMIES, TITLES, ENDINGS
from realms import terrain, cleared, unlocked

INK = "#14182f"
PANEL = "#1b223e"
LINE = "#536383"
PAPER = "#fff4da"
GOLD = "#ffce77"
MINT = "#87efcf"
MUTED = "#becee4"
RED = "#ff8877"


WEB_FONTS = {"title":"PlayfairDisplaySemibold.ttf", "bold":"Inter-SemiBold.otf",
             "body":"Inter-Regular.otf"}


@lru_cache(maxsize=128)
def font(size, style):
    if sys.platform=="emscripten":
        path = Path(__file__).parent/"fonts"/WEB_FONTS[style]
        return pg.font.Font(str(path),size)
    names = "georgia,notoserif,dejavuserif" if style=="title" else "segoeui,roboto,dejavusans"
    if pg.font.match_font(names):
        return pg.font.SysFont(names,size,style!="body")
    # The built-in font has a smaller em square than the platform fonts.
    fallback = pg.font.Font(None,round(size*1.45))
    fallback.set_bold(style!="body")
    return fallback


def text(s, msg, x, y, size=18, color=PAPER, style="body", center=False):
    if isinstance(s,hd.Canvas):
        w,h = font(size,style).size(msg)
        s.label(msg,pg.Rect(x-w//2 if center else x,y,w,h),size,style,color)
        return
    label = font(size,style).render(msg, True, color)
    s.blit(label,(x-label.get_width()//2 if center else x,y))


def diamond(s, x, y, radius, color):
    pg.draw.polygon(s, color, [(x,y-radius),(x+radius,y),(x,y+radius),(x-radius,y)])


def plate(s, x, y, w, h, edge=LINE, fill=INK):
    pg.draw.rect(s, "#101128", (x,y+3,w,h), border_radius=10)
    pg.draw.rect(s, fill, (x,y,w,h), border_radius=10)
    pg.draw.rect(s, edge, (x,y,w,h), 1, border_radius=10)


def veil(s, *, over_ui=False):
    tint = (10,16,40,168)
    if isinstance(s,hd.Canvas):
        if not over_ui and not s.labels:
            # Only a deferred scene is underneath. Fill the empty UI layer
            # instead of allocating and blending a screen-sized shadow.
            s.fill(tint)
            return
        # Labels beneath a modal must stay below its dimmer and controls.
        s.paint_labels(s)
        shadow = pg.Surface(s.get_size(),pg.SRCALPHA,32,s.get_masks())
    else:
        shadow = pg.Surface(s.get_size(),pg.SRCALPHA)
    shadow.fill(tint)
    s.blit(shadow,(0,0))


def map_base(art, lit, won):
    """Render the same terrain and gate the player sees on foot."""
    world = pg.Surface((1600,640))
    tile = pg.Surface((480,270))
    for y in range(0,640,270):
        for x in range(0,1600,480):
            art.draw(tile,(x,y),0,lit,won)
            world.blit(tile,(x,y))
    # One continuous skyline for the atlas, independent of the moving camera.
    sky = pg.Surface((1600,116))
    for y in range(116):
        sky.fill(pg.Color("#111a49").lerp("#b485b7",y/154),(0,y,1600,1))
    for j in range(200):
        sky.fill("#bddfe4",((j*313)%1600,(j*j*43)%114,2,2))
    pg.draw.circle(sky,"#fff6c4",(159,56),20)
    sky.blit(art.ground,(0,0))
    world.blit(sky,(0,0))
    return world


def small(s,msg,x,y,color=MUTED,size=16):
    text(s,msg,x,y,size,color,"bold")


def center(s,msg,x,y,size=18,color=PAPER,style="bold"):
    text(s,msg,x,y,size,color,style,True)


def keycap(s,key,x,y,accent=PAPER):
    w = max(29,font(15,"bold").size(key)[0]+16)
    pg.draw.rect(s,"#2b3452",(x,y,w,27),border_radius=5)
    pg.draw.rect(s,LINE,(x,y,w,27),1,5)
    s.fill(LINE,(x+5,y+24,w-10,1))
    center(s,key,x+w//2,y+2,15,accent)
    return w


def controls(s,y,items,buttons):
    """Place input targets alongside the keycaps, including player-defined bindings."""
    width = sum(max(29,font(15,"bold").size(key)[0]+16)+font(16,"bold").size(msg)[0]+30
                for key,msg in items)
    x = (1200-width)//2+11
    for key,msg in items:
        start = x
        x += keycap(s,key,x,y)+7
        small(s,msg,x,y+2,PAPER)
        x += font(16,"bold").size(msg)[0]+23
        if msg!="Walk" and key not in ("0-9","1-4","Arrows"):
            buttons.append((pg.Rect(start-5,y-6,x-start-12,39),key))


def numbers(s,x,y,buttons,spacing=49):
    for i,digit in enumerate("1234567890"):
        box = pg.Rect(x+i*spacing,y,spacing-5,34)
        pg.draw.rect(s,"#303957",box,border_radius=5)
        center(s,digit,box.centerx,y+4,18,PAPER)
        buttons.append((box,digit))


def progress(s,x,y,count,total,accent,w=178):
    step = w//total
    for i in range(total):
        pg.draw.rect(s,accent if i<count else LINE,(x+i*step,y,step-4,4),border_radius=2)


def badge(s,n,name,count,total,kind):
    c = COLORS[n-1]
    plate(s,19,16,338,87,LINE)
    diamond(s,61,59,30,c)
    diamond(s,61,59,27,PANEL)
    diamond(s,61,59,23,INK)
    center(s,str(n),61,42,25,c,"title")
    small(s,f"LEVEL {n}    /    {kind}   {count} of {total}",103,23,c,14)
    text(s,name,103,43,23,PAPER,"title")
    progress(s,104,85,count,total,c,232)


def prompt(s,msg,key,buttons):
    w = font(18,"bold").size(msg)[0]+77
    x = (1200-w)//2
    plate(s,x,544,w,47,GOLD)
    buttons.append((pg.Rect(x,544,w,47),key))
    keycap(s,key,x+10,554,GOLD)
    small(s,msg,x+50,555,PAPER,18)


def compass(s,pos,dest,title,kind,color):
    plate(s,837,16,344,78)
    compass_arrow(s,(881,55),pg.Vector2(dest)-pos,color)
    small(s,kind.upper(),923,25,color,15)
    text(s,title,922,48,21,PAPER,"title")


def compass_arrow(s,center,delta,color):
    mid = pg.Vector2(center)
    pg.draw.circle(s,LINE,center,24,1)
    for dx,dy in [(0,23),(0,-23),(-23,0),(23,0)]:
        diamond(s,mid.x+dx,mid.y+dy,3,color)
    if delta.length()>17:
        v = delta.normalize()
        normal = v.rotate(90)
        pg.draw.polygon(s,color,[mid+v*17,mid-v*10+normal*10,mid-v*5,mid-v*10-normal*10])
    else:
        diamond(s,*center,8,color)


def field_action(q,foes):
    tr,p = q.travel,q.patrol
    if p.level==1:
        action = tr.target(q)
        if not action and not tr.place:
            near = q.nearby()
            if near:
                action = "Battle   /   "+foes[p.nearest(q.pos)][1] if near[1]==5 else near[2]
        return action
    target = q.region.target(q)
    if target:
        action,i = target
        return action+"   /   "+p.roster[i][1] if action=="Battle" else action


def guidance(q,people):
    """Return the guide caption, objective and optional compass destination."""
    n,r = q.patrol.level,q.region
    if n==1 and q.travel.place:
        from travel import STOCK, WEST
        place = q.travel.place
        hint = ("Shop north   /   Exit south" if place in STOCK else
                "Head east to return" if place==WEST else "Head west to return")
        return "Local guide",hint,None
    if cleared(q,n):
        return f"Level {n} complete","Choose a realm" if n==8 else NAMES[n]+" open",None
    if n==1:
        i = q.focus
        name,pt,_,title,*_ = people[i]
        missing = q.missing(i)
        dest = min(missing,key=q.pos.distance_to) if missing else pt
        kind = "Complete" if i in q.done else f"{len(missing)} to find" if missing else f"Talk to {name}"
        return kind,title,dest
    if n==2:
        title,dest = r.objective(q)
        waypoint,crossing = route(r.pos,dest)
        category = "Light beacon" if dest in BEACONS else "Defeat"
        return "Via "+crossing if crossing else category,title,waypoint
    kind,name,_ = r.objective(q)
    return kind,name,r.waypoints(q)[0]


def field_hud(s,q,people,foes,buttons):
    tr,p = q.travel,q.patrol
    n = p.level
    c = COLORS[n-1]
    keys = q.prefs.keys
    r = q.region
    count,total,kind = (len(q.done),4,"Quests") if n==1 else (len(r.lit),3,"Beacons" if n==2 else "Seals")
    buttons.append((pg.Rect(19,16,338,87),keys["J"]))
    badge(s,n,(tr.place if n==1 else None) or NAMES[n-1],count,total,kind)
    plate(s,408,16,380,52)
    pg.draw.circle(s,"#d87b36",(436,42),12)
    pg.draw.circle(s,GOLD,(436,41),10)
    diamond(s,436,41,5,"#ce7029")
    small(s,str(tr.coins),456,29,GOLD,18)
    pg.draw.line(s,LINE,(520,30),(520,55))
    small(s,f"Foes  {len(p.defeated)}/4",542,30,PAPER,17)
    buttons.append((pg.Rect(643,16,145,52),"F1"))
    keycap(s,"F1",657,28,c)
    small(s,"Realms",704,30,c,17)
    action = field_action(q,foes)
    if action:
        prompt(s,action,keys["E"],buttons)
    kind,title,dest = guidance(q,people)
    if dest is None:
        complete = not (n==1 and tr.place)
        plate(s,837,16,344,78,c if complete else LINE)
        small(s,kind.upper(),861,26,c,15)
        if complete:
            buttons.append((pg.Rect(837,16,344,78),"F1"))
            title = "F1    "+title
        text(s,title,861,48,19 if complete else 20,PAPER,"title")
    else:
        if n>=3:
            kind += "    /    Tab to track"
        compass(s,q.pos if n==1 else r.pos,dest,title,kind,c)
    plate(s,19,604,1162,54)
    if q.timer>0:
        # Keep the toolbar active even when the guide is speaking.
        y = 115 if action else 545
        w = min(1162,font(18,"bold").size(q.message)[0]+48)
        plate(s,(1200-w)//2,y,w,46,LINE)
        center(s,q.message,600,y+11,18,GOLD)
    items = [("".join(keys[k] for k in "WASD"),"Walk"),(keys["E"],"Interact"),
             (keys["J"],"Journal" if n==1 else "Map"),(keys["I"],"Bag"),(keys["M"],"Maths")]
    if n!=2:
        items.append(("Tab","Track"))
    if len(q.done)==4:
        items.append((keys["L"],"Resume" if n==1 else "Home"))
    items += [("F5","Save"),("Esc","Menu")]
    controls(s,617,items,buttons)


@lru_cache(maxsize=1)
def _atlas_sheet():
    # Built by build_atlas.py so opening the browser map doesn't construct
    # every realm and evict the player's current terrain from the cache.
    return pg.image.load(str(Path(__file__).with_name("atlas.png"))).convert()


@lru_cache(maxsize=8)
def panorama(level):
    if sys.platform=="emscripten":
        return _atlas_sheet().subsurface(0,(level-1)*201,480,201)
    frame = pg.Surface((480,270))
    if level==1:
        from main import landscape
        sky,land = landscape()
        frame.blit(sky,(0,0))
        frame.blit(land,(0,0))
    elif level==2:
        from frost_art import FrostArt
        FrostArt().draw(frame,(150,0),1,set(),False)
    else:
        terrain(level).draw(frame,(470,0),1,False)
    return frame.subsurface((0,0,480,201))


def atlas_rect(n):
    return pg.Rect(48+280*((n-1)%4),118+207*((n-1)//4),264,188)


def dim_preview(s,rect,alpha):
    if isinstance(s,hd.Canvas):
        s.fill((*pg.Color(INK)[:3],alpha),rect)
    else:
        shade = pg.Surface(rect.size)
        shade.fill(INK)
        shade.set_alpha(alpha)
        s.blit(shade,rect)


def atlas(s,q,chosen,buttons):
    s.fill("#0e1428")
    for j in range(190):
        x,y = (j*307)%1200,(j*j*39)%675
        diamond(s,x,y,1+j%2,"#303d56")
    text(s,"The Eight Realms",49,32,36,PAPER,"title")
    available = unlocked(q)
    won = sum(cleared(q,n) for n in range(1,9))
    small(s,f"{won}   /   8    COMPLETE",903,34,GOLD)
    progress(s,903,68,won,8,GOLD,242)
    for n in range(1,9):
        r = atlas_rect(n)
        buttons.append((r,("realm",n)))
        current = n==q.patrol.level
        active = n==chosen
        locked = n>available
        c = COLORS[n-1] if not locked else MUTED
        plate(s,*r,GOLD if active else LINE,PANEL if active else INK)
        frame = pg.Rect(r.x+2,r.y+2,260,109)
        hd.backdrop(s.subsurface(frame),panorama(n),pg.transform.smoothscale)
        if locked:
            dim_preview(s,frame,140)
        tag = "HERE" if current else "LOCKED" if locked else "CLEARED" if cleared(q,n) else "OPEN"
        pg.draw.rect(s,INK,(r.x+11,r.y+12,91,25),border_radius=4)
        center(s,tag,r.x+56,r.y+15,13,c)
        small(s,f"{n:02}",r.x+16,r.y+127,c,19)
        text(s,NAMES[n-1],r.x+51,r.y+123,21,PAPER if not locked else MUTED,"title")
        small(s,TITLES[n-1],r.x+51,r.y+154,c,15)
        if active:
            pg.draw.rect(s,GOLD,r.inflate(6,6),3,10)
    center(s,atlas_description(q,chosen),600,540,19,COLORS[chosen-1])
    controls(s,607,[("Arrows","Choose"),("Enter","Travel"),("F1","Close"),("Esc","Back")],buttons)


def atlas_description(q,chosen):
    available = unlocked(q)
    if chosen>available:
        msg = "Complete "+NAMES[chosen-2]+" to unlock "+NAMES[chosen-1]+"."
    elif chosen==1:
        msg = "Visit the merchants or complete the royal coronation."
    elif cleared(q,chosen):
        msg = "Chapter complete. Return for treasure and unfinished business."
    else:
        goal = "Light the three watchfires" if chosen==2 else GUIDES[chosen][2]
        boss = "Winter King" if chosen==2 else ENEMIES[chosen][-1][0]
        msg = goal.rstrip(".")+".    /    Boss    "+boss
    return msg


def realm_map(s,q,area):
    """Fit terrain into the map area, then draw legible markers at UI resolution."""
    r,p = q.region,q.patrol
    n = p.level
    c = COLORS[n-1]
    winter = n==2
    sites = BEACONS if winter else r.sites
    chests = CHESTS if winter else r.chests
    if winter:
        stamp = (frozenset(r.lit),3 in p.defeated)
        if getattr(r,"map_stamp",None)!=stamp:
            r.map_stamp = stamp
            r.map_image = map_base(r.background,r.lit,stamp[1])
        picture = r.map_image
    else:
        picture = terrain(n).world
    width,height = picture.get_size()
    bounds = picture.get_rect().fit(area)
    hd.backdrop(s.subsurface(bounds),picture,pg.transform.smoothscale)
    pg.draw.rect(s,LINE,bounds,2)
    def point(pos):
        return pg.Vector2(bounds.left+pos[0]*bounds.w/width,bounds.top+pos[1]*bounds.h/height)
    if not winter:
        pts = [point(r.pos)]+[point(pt) for pt in r.waypoints(q)]
        if len(pts)>1:
            pg.draw.lines(s,INK,False,pts,5)
            pg.draw.lines(s,GOLD,False,pts,2)
        x,y = point(r.gate)
        pg.draw.rect(s,MINT if len(r.lit)==3 else RED,(x-6,y-16,12,32))
    for i,pt in enumerate(sites):
        x,y = point(pt)
        diamond(s,x,y,15,INK)
        diamond(s,x,y,11,GOLD if i in r.lit else MINT)
        center(s,str(i+1),x,y-9,13,INK)
    for i,(pos,*_) in enumerate(p.roster):
        if i not in p.defeated:
            x,y = point(pos)
            pg.draw.circle(s,INK,(x,y),11)
            center(s,"\u00d7",x,y-14,21,RED)
    for i,pos in enumerate(chests):
        if i not in r.treasures:
            x,y = point(pos)
            pg.draw.rect(s,INK,(x-9,y-7,18,14))
            pg.draw.rect(s,GOLD,(x-6,y-4,12,8))
    x,y = point(GUIDE if winter else r.npc)
    pg.draw.circle(s,INK,(x,y),10)
    center(s,"!",x,y-11,16,c)
    x,y = point(r.pos)
    if isinstance(s,hd.Canvas):
        # Keep nearby map symbols behind Pip's position marker.
        s.paint_labels(s,pg.Rect(x-12,y-12,24,24))
    pg.draw.circle(s,INK,(x,y),12)
    pg.draw.circle(s,"white",(x,y),9,5)
    return bounds


def landmark(q,i):
    r,p = q.region,q.patrol
    names = WINTER_NAMES if p.level==2 else r.names
    title = f"{i+1}    {names[i]}" if i<3 else "Final guardian"
    done = i in r.lit if i<3 else i in p.defeated
    status = "Restored" if i<3 else "Defeated"
    if not done:
        status = "Solve the rune" if i in p.defeated else "Defeat "+p.roster[i][1]
    color = MINT if done else GOLD if getattr(r,"tracked",None)==i else PAPER
    return title,status,color


def journal(s,q,people,groups,buttons):
    veil(s)
    p = q.patrol
    n = p.level
    c = COLORS[n-1]
    plate(s,36,28,1128,613,LINE)
    small(s,f"LEVEL {n}     /     "+NAMES[n-1].upper(),72,48,c,15)
    text(s,TITLES[n-1],70,70,29,PAPER,"title")
    if n==1:
        small(s,f"Quests   {len(q.done)} / 4       Maths   {p.solved} / 3",850,72,c,17)
        for i,(name,_,_,title,hint,_) in enumerate(people):
            y = 127+i*104
            buttons.append((pg.Rect(70,y,1060,89),("focus",i)))
            tracked = q.focus==i
            plate(s,70,y,1060,89,c if tracked else LINE,PANEL if tracked else INK)
            sprite = pg.transform.scale_by(npc(i),1.4)
            s.blit(sprite,sprite.get_rect(center=(123,y+43)))
            text(s,title,175,y+12,22, c if tracked else PAPER,"title")
            small(s,hint.format_map(q.prefs.keys) if q.missing(i) else "Return to "+name+"." if i not in q.done else "Completed with "+name+".",175,y+48)
            status = "Done" if i in q.done else f"{len(groups[i])-len(q.missing(i))} / {len(groups[i])}"
            small(s,status,1028,y+28,MINT if i in q.done else GOLD,19)
            progress(s,982,y+62,len(groups[i])-len(q.missing(i)),len(groups[i]),c,116)
    else:
        r = q.region
        small(s,f"{len(r.treasures)} / 3  chests       {len(r.lit)} / 3  seals       {len(p.defeated)} / 4  foes",768,73,c,17)
        realm_map(s,q,pg.Rect(70,128,765,419))
        for i in range(4):
            y = 130+82*i
            if n!=2 and i<3 and i not in r.lit:
                buttons.append((pg.Rect(852,y,250,70),("track",i)))
            title,status,color = landmark(q,i)
            text(s,title,858,y,20,color,"title")
            small(s,status,859,y+31,MUTED,15)
            s.fill(LINE,(859,y+64,245,1))
        small(s,"Gate open" if len(r.lit)==3 else "Gate sealed",859,464,c,18)
        small(s,"White ring   Pip     /     \u00d7   Enemy",858,504)
        small(s,"Gold box   Chest     /     !   Guide",858,530)
    items = [(q.prefs.keys["J"],"Close"),("F1","Realms"),("F2","Sound"),("F5","Save"),("F9","Load"),("R","Restart")]
    if n!=2:
        items.insert(1,("Tab","Track"))
    controls(s,583,items,buttons)


@lru_cache(maxsize=4)
def npc(index):
    from patrol import figure
    return figure(index)


def lock_card(s,q,buttons):
    f = q.region
    i,n = f.lock,q.patrol.level
    winter = n==2
    c = COLORS[n-1]
    mode = "number" if winter else f.mode
    task = LOCKS[i] if winter else f.puzzle
    name = WINTER_NAMES[i] if winter else f.names[i]
    veil(s)
    plate(s,182,79,836,517,c)
    center(s,NAMES[n-1].upper()+"     /     "+name.upper(),600,111,16,c)
    center(s,task[0],600,148,32,PAPER,"title")
    progress(s,496,208,len(f.lit),3,c,213)
    if mode=="number":
        center(s,task[1],600,254,29,PAPER,"title")
        plate(s,493,325,214,60,GOLD,PANEL)
        center(s,f.entry+"_",600,336,28,GOLD,"title")
        numbers(s,358,396,buttons)
        tip = task[3] if f.hint else "Enter your answer. You can try again without a penalty."
        keys = [("0-9","Type"),("Backspace","Edit")]
    elif mode=="echo":
        show = f.echo_step(q)
        for j,color in enumerate((MINT,GOLD,RED,"#cab3ff"),1):
            x = 335+j*106
            buttons.append((pg.Rect(x-37,247,74,74),str(j)))
            lit = show==j
            plate(s,x-37,247,74,74,color,color if lit else PANEL)
            center(s,str(j),x,266,28,INK if lit else color,"title")
        center(s,"   ".join(f.entry or "_"),600,356,26,PAPER,"title")
        tip = "Enter the notes in the order they flash. There is no time limit."
        if f.hint:
            tip = "Try this order     "+"   ".join(task[1])
        keys = [("1-4","Play"),("Space","Replay"),("Backspace","Edit")]
    else:
        _,target,up,down = task
        center(s,f"Heat   {f.heat}     /     Target   {target}",600,254,30,PAPER,"title")
        pg.draw.rect(s,LINE,(300,332,600,17),border_radius=5)
        pg.draw.rect(s,RED,(300,332,15*f.heat,17),border_radius=5)
        x = 300+15*target
        s.fill(GOLD,(x-2,319,4,44))
        for x,key,caption in ((348,"Left",f"Cool by {down}"),(632,"Right",f"Heat by {up}")):
            box = pg.Rect(x,370,220,51)
            plate(s,*box,c,PANEL)
            center(s,caption,box.centerx,381,20,c)
            buttons.append((box,key))
        tip = "Go past the target, then cool until the two values match." if f.hint else "Use the arrow keys to reach the target exactly."
        keys = [("Left","Cool"),("Right","Heat"),("Backspace","Reset")]
    center(s,tip,600,452,18,c)
    controls(s,520,keys+[("Enter","Submit"),("Esc","Leave")],buttons)


def ending(s, chapter, t, error, travel_key,buttons):
    veil(s)
    c = COLORS[chapter-1]
    plate(s,185,42,830,585,c)
    image = panorama(chapter)
    skyline = image.subsurface(0,0,image.get_width(),round(image.get_height()*159/342))
    hd.backdrop(s.subsurface(193,50,814,159),skyline)
    for j in range(32):
        diamond(s,206+int((j*199+math.sin(t+j)*8)%784),60+int((j*81-t*16)%140),j%3+1,GOLD)
    s.fill(c,(194,207,812,2))
    diamond(s,600,207,38,c)
    diamond(s,600,207,35,INK)
    center(s,str(chapter),600,190,25,c,"title")
    center(s,"ALL EIGHT REALMS COMPLETE" if chapter==8 else f"LEVEL {chapter}    /    COMPLETE",600,259,16,c)
    title,line1,line2 = ENDINGS[chapter-1]
    center(s,title,600,293,35,PAPER,"title")
    center(s,line1,600,366,19,PAPER,"body")
    center(s,line2,600,399,19,PAPER,"body")
    progress(s,417,460,chapter,8,c,370)
    center(s,error or ("Adventure complete    /    Progress saved" if chapter==8 else NAMES[chapter]+" unlocked    /    Progress saved"),600,482,17,c)
    controls(s,555,[(travel_key,"Travel to "+NAMES[chapter%8]),("Enter","Stay here")],buttons)


def confirmation(s, mode,buttons):
    veil(s)
    plate(s,231,191,738,291,GOLD)
    title = "Restart all eight levels?" if mode=="restart" else "Load the last save?"
    desc = ("Starting over replaces your saved adventure."
            if mode=="restart" else "Progress since your last save will be lost.")
    center(s,title,600,243,28,PAPER,"title")
    center(s,desc,600,313,19,MUTED,"body")
    controls(s,396,[("Enter","Confirm"),("Esc","Cancel")],buttons)
