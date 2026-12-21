"""Duel scenes for the eight chapters. Sprites and effects are drawn on a native pixel grid."""
from functools import lru_cache
from math import sin, cos, tau
import random

import pygame as pg

INK = "#111530"
FROST = "#acf9ff"
ICE = "#61cdff"
IVORY = "#ffeed3"
GOLD = "#ffca70"


def snow_beast(index):
    """The four guardians face left, ready for both field and battle."""
    s = pg.Surface((52, 52), pg.SRCALPHA)
    poly = lambda color, *points: pg.draw.polygon(s, color, points)
    oval = lambda color, *bounds: pg.draw.ellipse(s, color, bounds)

    def gem(x, y, size, color):
        poly(color, (x,y-size), (x-size//2,y), (x,y+size), (x+size//2,y))
        poly("white", (x,y-size+1), (x-size//2,y), (x,y))

    def eyes(y, color, gap):
        for x in (24-gap, 24+gap):
            oval(INK, x-2,y-1,5,8)
            s.fill(color, (x-1,y,3,5))
            s.fill("white", (x-1,y,2,2))

    if index == 0:
        # Ice jelly with a crown of faceted shards.
        for x,y,h in [(17,24,7), (32,21,9), (24,18,12)]:
            gem(x,y,h,ICE)
        oval(INK, 1,37,49,14)
        oval(INK, 5,19,41,31)
        oval("#245596", 2,39,46,10)
        oval("#439cd7", 6,20,39,29)
        oval("#71e4f7", 7,20,35,24)
        oval(FROST, 10,21,26,11)
        for x in (11,23,34):
            oval("#439cd7", x-5,39,12,9)
            oval("#71e4f7", x-5,37,12,8)
        oval("white", 13,23,8,4)
        oval("white", 9,28,3,3)
        eyes(32, "#23306c", 7)
        for x in (11,33):
            s.fill("#e9a4dc", (x,38,4,2))
        pg.draw.lines(s, INK, False, [(21,38),(22,39),(25,39),(26,38)])
    elif index == 1:
        # Long-eared bat with iridescent wing membranes.
        for sign in (-1,1):
            def wing(color,*pts):
                poly(color,*[(25+sign*x,y) for x,y in pts])
            wing(INK, (6,25),(16,9),(25,5),(24,32),(18,27),(14,35),(7,32))
            wing("#734ead", (8,24),(16,11),(24,6),(23,29),(18,25),(14,33),(8,31))
            wing("#cd96fb", (8,26),(16,12),(24,7),(17,16),(18,25),(15,19))
            wing(INK, (3,20),(11,4),(13,25))
            wing("#ef97d2", (5,19),(10,10),(11,23))
            wing(INK, (6,40),(7,49),(2,44))
        oval("#241742",12,15,28,31)
        oval("#6756b3",13,16,26,27)
        oval("#443c91",15,23,21,19)
        poly("#b69bff",(15,31),(26,44),(36,31),(26,35))
        oval(INK,14,21,22,14)
        eyes(24, "#ffc36c", 5)
        for x in (21,27):
            poly(IVORY,(x,31),(x+2,31),(x+1,35))
        gem(24,17,5, "#ff80cc")
    elif index == 2:
        # Horned imp in a pointed winter mantle.
        for sign in (-1,1):
            def side(color,*pts):
                poly(color,*[(25+sign*x,y) for x,y in pts])
            side(INK, (6,18),(14,12),(18,1),(20,16),(12,25))
            side(FROST, (8,18),(15,12),(18,5),(19,15),(11,24))
            side("#438ac7", (8,18),(19,14),(12,24))
            side(INK, (7,24),(24,20),(18,28),(9,30))
            side("#5ac6cb", (9,25),(21,22),(13,28))
            side(INK, (11,32),(21,29),(23,41),(14,41))
            side("#347788", (12,32),(20,30),(22,39),(14,39))
            side(INK, (8,40),(12,50),(4,50),(3,42))
            gem(25+sign*19,35,5,ICE)
        oval(INK,11,11,29,35)
        oval("#34868c",12,12,27,31)
        oval("#54d7c7",13,13,24,20)
        oval("#143457",14,18,22,15)
        eyes(22, "#ff8674", 6)
        poly(ICE,(9,29),(24,34),(40,29),(24,44))
        poly(FROST,(9,29),(24,34),(40,29),(24,38))
        gem(24,15,6, "#1182a6")
        gem(24,37,4,GOLD)
    else:
        # Carved mask, white fox fur, heavy indigo cloak and a crystal staff.
        poly(INK,(14,22),(38,22),(50,50),(5,50))
        poly("#524494",(17,23),(37,23),(47,48),(9,48))
        poly("#736dc9",(20,26),(38,26),(43,45),(12,45))
        poly(INK,(20,29),(31,29),(36,48),(14,48))
        poly("#345096",(20,28),(30,28),(33,47),(16,47))
        s.fill(GOLD, (23,30,2,17))
        s.fill(GOLD, (16,39,17,2))
        for x in range(9,43,5):
            oval("#b4caec", x,45,6,5)
        oval(INK,10,7,30,27)
        oval("#4468ad",11,8,28,25)
        oval(INK,13,13,22,18)
        eyes(19, FROST, 6)
        for x in range(8,40,4):
            y = 22+min(x-8,40-x)//3
            oval("#afcbed",x,y,6,8)
            oval("white",x,y,6,5)
        poly("#b77145",(10,2),(18,8),(24,1),(30,8),(39,2),(35,17),(13,17))
        poly(GOLD,(11,3),(18,11),(24,2),(30,11),(38,3),(34,14),(14,14))
        gem(24,11,6, "#3775dd")
        gem(24,32,5, GOLD)
        s.fill(INK, (4,19,4,31))
        s.fill(GOLD, (5,20,2,28))
        gem(6,15,10,"#539bec")
        gem(6,15,6,FROST)
        oval("#89a6df", 1,30,11,8)
        oval("#addcf2", 2,30,9,5)

    return s.subsurface(s.get_bounding_rect()).copy()


@lru_cache(maxsize=1)
def arena():
    rng = random.Random(222)
    s = pg.Surface((480,190))
    for y in range(140):
        s.fill(pg.Color("#1c1c4d").lerp("#db91ac",y/140),(0,y,480,1))
    for j in range(300):
        s.fill(rng.choice(["#e4d9ff","#adabed"]),(rng.randrange(480),rng.randrange(115),1,1))
    for x in range(480):
        h = int(58+sin(x/43)*16+cos(x/21)*6)
        for y in range(34):
            strength = (1-y/34)*(.36+.15*sin(x/14)+.06*sin(x/3))
            s.set_at((x,h-y),s.get_at((x,h-y)).lerp("#35fff2",strength))
    pg.draw.circle(s, "#ffebdb", (240,66), 22)
    for depth,base,color,snow in [(0,98,"#545796","#cecae5"),(1,128,"#383f75","#929ccf")]:
        for x in range(-12,546,62):
            y = base - rng.randrange(26,49)
            pg.draw.polygon(s,color,[(x-87,144),(x,y),(x+85,144)])
            pg.draw.polygon(s,"#6466a2" if not depth else "#434e86",[(x-87,144),(x,y),(x-18,144)])
            pg.draw.polygon(s,snow,[(x-32,y+32),(x,y),(x+20,y+19),(x+1,y+12),(x-8,y+24),(x-9,y+16)])
    for y in range(122,190):
        s.fill(pg.Color("#80a3cb").lerp("#334173",(y-122)/68),(0,y,480,1))
    for _ in range(1300):
        s.fill(rng.choice(["#a4cbe3","#5c83b8"]),(rng.randrange(480),rng.randrange(122,190),rng.randrange(1,8),1))
    for x in range(-10,500,10):
        h = rng.randrange(13,36) + max(0, abs(x-240)-171)
        for j in range(3):
            y = 126-j*h//4
            pg.draw.polygon(s, "#242956", [(x-13,y),(x,y-h//2),(x+13,y)])
            pg.draw.polygon(s, "#738bc3", [(x-9,y-5),(x,y-h//2),(x+9,y-5),(x,y-9)])
    for x in (30,450):
        for y in range(46,147,9):
            s.fill("#191932",(x-11,y,23,9))
            s.fill("#454077",(x-9,y,15,8))
            s.fill("#6773aa",(x-8,y,2,8))
        for y in (43,62,120,137):
            s.fill("#171932",(x-14,y,29,7))
            s.fill("#ccaf88",(x-14,y+2,29,1))
        s.fill("#ccdafa",(x-15,42,31,4))
        pg.draw.polygon(s,FROST,[(x,77),(x-5,89),(x,101),(x+5,89)],2)
    for x in (126,354):
        pg.draw.ellipse(s,"#252445",(x-82,148,164,31))
        pg.draw.ellipse(s,"#5c73a3",(x-82,144,164,30))
        pg.draw.ellipse(s,"#bdd7ec",(x-82,139,164,30))
        pg.draw.ellipse(s,"#859dc8",(x-76,142,152,25))
        for j in range(16):
            ang = tau*j/16
            s.fill(IVORY,(x+int(65*cos(ang)),154+int(9*sin(ang)),3,2))
    return s


@lru_cache(maxsize=12)
def font(size, serif=False):
    return pg.font.SysFont("georgia" if serif else "segoeui",size,True)



NIGHT = "#14182f"
PANEL = "#1b223e"
MINT = "#87efcf"
MUTED = "#becee4"
LINE = "#536383"

# Sky, horizon, far silhouette, foreground and reflected light.
LANDSCAPES = {
    1: ("#735795","#ffb97c","#835777","#33554d","#ffe197"),
    3: ("#193451","#65cea6","#387173","#17344c","#beff9c"),
    4: ("#2e86ba","#ffdfb0","#208caa","#153855","#81fff2"),
    5: ("#70408a","#ffac57","#b9614f","#522e54","#ffc859"),
    6: ("#291939","#ed6741","#642d40","#241c38","#ff9d47"),
    7: ("#1a1c44","#a470bd","#593c80","#1b183d","#ffd37e"),
    8: ("#5484ba","#ffe9ab","#8275b4","#474068","#fff7be"),
}


@lru_cache(maxsize=7)
def vista(level):
    rng = random.Random(479*level)
    high,low,far,near,spark = LANDSCAPES[level]
    s = pg.Surface((480,190))
    def rect(c,x,y,w,h):
        s.fill(c,(x,y,w,h))
    def circle(c,x,y,r):
        pg.draw.circle(s,c,(x,y),r)
    def poly(c,*pts):
        pg.draw.polygon(s,c,pts)
    def line(c,a,b,w=1):
        pg.draw.line(s,c,a,b,w)
    def gear(x,y,r):
        for j in range(12):
            a = tau*j/12
            line(near,(x,y),(x+r*cos(a),y+r*sin(a)),8)
        circle(near,x,y,r-3)
        pg.draw.circle(s,spark,(x,y),r-9,2)
        circle(far,x,y,r//2)
        for j in range(6):
            a = tau*j/6
            line(near,(x,y),(x+r//2*cos(a),y+r//2*sin(a)),4)
        circle(spark,x,y,5)

    for y in range(190):
        rect(pg.Color(high).lerp(low,min(y/130,1)),0,y,480,1)
    if level in (3,6,7):
        for _ in range(120):
            rect(spark,rng.randrange(480),rng.randrange(110),1,1)
    halo = pg.Surface((96,96))
    for r in range(48,18,-1):
        pg.draw.circle(halo,pg.Color("#000000").lerp(spark,.52*((48-r)/29)**2),(48,48),r)
    s.blit(halo,(191,28),special_flags=pg.BLEND_RGB_ADD)
    circle(IVORY if level in (4,8) else spark,239,76,19)
    if level==3:
        circle(pg.Color(high).lerp(low,.39),246,71,17)
    for _ in range(22):
        x,y = rng.randrange(480),rng.randrange(41,102)
        rect(pg.Color(low).lerp(high,.36),x,y,rng.randrange(12,44),1)
    for x in range(-30,510,46):
        h = rng.randrange(78,119)
        poly(far,(x-70,138),(x,h),(x+75,138))
    if level in (1,7,8):
        for x in (23,74,157,185,294,324,386,439):
            y = rng.randrange(51,102)
            rect(far,x-15,y,30,84)
            rect(near,x+6,y,9,84)
            poly(near,(x-18,y),(x,y-29),(x+19,y))
            for wy in range(y+7,123,11):
                rect(spark,x-6,wy,4,6)
            if level==7:
                circle(spark,x,y,10)
                line(near,(x,y-8),(x,y+1),2)
                line(near,(x,y),(x-5,y+4),2)
            else:
                rect(near,x,y-42,1,17)
                poly("#cd4c56",(x,y-42),(x+14,y-39),(x,y-35))
    if level==8:
        for x in range(0,500,11):
            y = rng.randrange(117,137)
            circle("#ffecda",x,y,rng.randrange(12,25))
            circle("#dec6dc",x,y+16,18)
    if level in (1,3):
        for x in range(-4,496,13):
            y = rng.randrange(73 if level==3 else 98,127)
            rect(near,x,y,6,70)
            circle(near,x,y,20)
            for _ in range(10):
                circle(pg.Color(near).lerp(far,rng.uniform(.3,.9)),x+rng.randrange(-18,18),y-rng.randrange(7,24),rng.randrange(3,12))
        for x in (15,440):
            rect(near,x,0,26,158)
            for _ in range(10):
                circle(near,x+rng.randrange(-42,49),rng.randrange(14,43),22)
        if level==3:
            for x in range(0,480,21):
                y = rng.randrange(15,75)
                line(near,(x,0),(x,y),2)
                circle(spark,x,y,2)
    if level==5:
        for x,y in ((52,58),(128,86),(375,75),(438,59)):
            poly(far,(x-77,140),(x,y),(x+77,140))
            poly(near,(x-77,140),(x,y),(x-12,140))
            poly(spark,(x-8,y+9),(x,y),(x+8,y+9))
    if level==6:
        for x,y in ((100,60),(310,90),(432,66)):
            poly(near,(x-90,136),(x-21,y),(x+21,y),(x+97,136))
            for w,col in ((8,"#ff5b36"),(3,GOLD)):
                pg.draw.lines(s,col,False,[(x-20,y),(x+19,y),(x-5,87),(x+24,137)],w)
        for x in range(0,480,31):
            rect(near,x,0,3,46)
            circle(spark,x,46,3)

    water = pg.Color(near).lerp(far,.45)
    if level==6:
        water = pg.Color("#ed4c33")
    if level!=8:
        rect(water,0,129,480,61)
    for j in range(520):
        y = rng.randrange(132,190)
        x = rng.randrange(480)
        col = pg.Color(water).lerp(spark, rng.uniform(.18,.8) if abs(x-240)<22 or level==6 else .13)
        rect(col,x,y,rng.randrange(2,18),1)

    for x in (30,450):
        if level==7:
            gear(x,72,34)
            gear(x,129,26)
        elif level==4:
            line(near,(x,155),(x,57),7)
            for j in range(7):
                a = j*tau/7
                poly(near,(x,57),(x+34*cos(a),50+15*sin(a)),(x+58*cos(a),64+31*sin(a)))
                line("#288880",(x,57),(x+37*cos(a),53+18*sin(a)),2)
            circle(GOLD,x-5,66,4)
            circle(GOLD,x+4,64,4)
        elif level in (5,6,8):
            rect(near,x-11,23,22,133)
            rect(far,x-8,20,6,125)
            for y in (42,58,128,144):
                rect(near,x-16,y,32,9)
                rect(spark,x-16,y,32,2)
            poly(spark,(x-7,91),(x,73),(x+7,91),(x,109))
            poly(near,(x-4,91),(x,82),(x+4,91),(x,100))
    for x in (126,354):
        for j,color in enumerate((INK,near,spark,far)):
            pg.draw.ellipse(s,color,(x-84,150-j*4,168,31))
        for j in range(16):
            a = tau*j/16
            rect(IVORY,x+int(65*cos(a)),154+int(9*sin(a)),3,2)
    return s


def task_board(canvas,p,tasks,buttons):
    shade = pg.Surface(canvas.get_size())
    shade.fill("#0a1028")
    shade.set_alpha(174)
    canvas.blit(shade,(0,0))
    def label(msg,x,y,size,color=IVORY,title=False):
        canvas.blit(font(size,title).render(msg,True,color),(x,y))
    pg.draw.rect(canvas,NIGHT,(148,84,904,504),border_radius=17)
    pg.draw.rect(canvas,GOLD,(148,84,904,504),2,17)
    label("MATHS   /   VILLAGE REQUESTS",193,117,16,MINT)
    label(f"{p.solved} of {len(tasks)} solved",814,116,18,GOLD)
    for j in range(len(tasks)):
        canvas.fill(MINT if j<p.solved else LINE,(194+j*274,164,264,4))
    if p.solved < len(tasks):
        title,prompt,_ = tasks[p.solved]
        label(title,194,195,32,GOLD,True)
        label(prompt,194,265,20)
        pg.draw.rect(canvas,PANEL,(194,334,812,80),border_radius=9)
        label("YOUR ANSWER",216,360,18,MUTED)
        label(p.answer+"_",397,349,32,MINT,True)
        from chapter_ui import numbers
        numbers(canvas,548,357,buttons,44)
    else:
        label("Village scholar",194,204,34,GOLD,True)
        label("All three requests complete!",194,276,24)
        label("Rewards earned     +30 crowns      +12 maximum HP",194,346,21,MINT)
    label(p.note if p.solved<len(tasks) else "Your rewards carry into every region.",194,443,18,MINT)
    canvas.fill(LINE,(194,502,812,1))
    choices = [(194,"Enter","Submit"),(410,"Backspace","Edit")] if p.solved<len(tasks) else []
    for x,key,hint in choices+[(822,"Esc","Return")]:
        buttons.append((pg.Rect(x,518,185,48),key))
        tile=font(16).render(key,True,NIGHT)
        pg.draw.rect(canvas,GOLD,(x,525,tile.get_width()+22,32),border_radius=5)
        canvas.blit(tile,(x+11,529))
        label(hint,x+tile.get_width()+36,528,17)

def battle_scene(p,density=1):
    """Animate the arena on its native grid, independently of the controls."""
    now = pg.time.get_ticks()
    t = now/1000
    elapsed = (now-p.last_hit)/1000
    scene = (arena() if p.level==2 else vista(p.level)).copy()
    i = p.enemy
    color = "#e2ecff" if p.level==2 else LANDSCAPES[p.level][-1]
    direction = 1 if p.level in (1,2,4,8) else -1
    for n in range(round((72 if p.level==2 else 41)*density)):
        x = int((n*41-6*t)%480)
        y = int((n*79+direction*(14+n%12)*t)%190)
        scene.fill(color,(x,y,1+n%2,1))
    for x,art in [(126,p.hero),(354,p.field_sprite(i))]:
        enemy = x>240
        pg.draw.ellipse(scene,"#596191" if p.level==2 else LANDSCAPES[p.level][3],(x-36,148,72,11))
        bounce = sin(4*t+x)*(3 if enemy else 1)
        impact = elapsed-(0 if enemy else .24)
        hurt = p.last_dealt if enemy else p.last_taken
        offset = int(6*sin(impact*28)) if hurt and 0<impact<.22 else 0
        sprite = pg.transform.scale_by(art,min(100/art.get_height(), 2.15) if enemy and i==3 else 1.65)
        if enemy and p.enraged:
            for j in range(round(30*density)):
                a = (j*.19+t*.9)%1
                scene.fill("#ffc682",(x+int(40*sin(5*j+t)),151-int(a*72),2,3))
        if hurt and 0<=impact<.15:
            sprite.fill((115,100,80,0),special_flags=pg.BLEND_RGBA_ADD)
        scene.blit(sprite,sprite.get_rect(midbottom=(x+offset,154+int(bounce))))
        if hurt and 0<=impact<.38:
            for j in range(round(11*density)):
                a = tau*j/max(1,round(11*density))
                r = 13+impact*109
                scene.fill("#fff6c7",(x+int(r*cos(a)),118+int(r*sin(a)),2,2))
            if impact<.21:
                pg.draw.line(scene,IVORY,(x-36,142),(x+32,91),max(1,5-int(impact*24)))
        if not enemy and p.blocked and elapsed<.48:
            pg.draw.ellipse(scene,FROST,(145,72,37,81),2)
    return scene


def duel(canvas,p,buttons,density=1):
    """A single nonblocking frame. A button press always resolves immediately."""
    scene = battle_scene(p,density)
    elapsed = (pg.time.get_ticks()-p.last_hit)/1000
    _,name,total,_,_ = p.roster[p.enemy]
    threat_color = "#ff9c80" if p.heavy else GOLD
    pg.transform.scale(scene,(1200,475),canvas.subsurface(0,0,1200,475))

    def text(msg,x,y,size=19,color=IVORY,serif=False,center=False):
        art = font(size,serif).render(msg,True,color)
        canvas.blit(art,(x-art.get_width()//2 if center else x,y))

    def plate(x,y,w,h,color,edge):
        pg.draw.rect(canvas,color,(x,y,w,h),border_radius=10)
        pg.draw.rect(canvas,edge,(x,y,w,h),2,10)

    for x,title,hp,limit,color in [(24,"Pip",p.hp,p.maximum,"#6ce2c3"),(790,name,p.foe,total,"#ff8e82")]:
        plate(x,18,386,86,NIGHT,LINE)
        text(title,x+18,26,25,IVORY,True)
        text(f"{hp} / {limit} HP",x+300,31,18,color,center=True)
        canvas.fill("#493c5b",(x+18,69,350,14))
        canvas.fill(color,(x+18,69,int(350*hp/limit),14))
        canvas.fill("#fff4da",(x+18,69,int(350*hp/limit),2))
    plate(425,18,350,86,PANEL,GOLD)
    phase = "Phase II" if p.enraged else f"Level {p.level}"
    text(f"{phase}    /    Turn {p.turn}",600,27,18,IVORY,center=True)
    strike = "Heavy strike" if p.heavy else "Next strike"
    text(f"{strike}    {p.incoming} damage",600,56,21,threat_color,center=True)

    for x,n,age in [(885,p.last_dealt,elapsed),(315,p.last_taken,elapsed-.24)]:
        if n and 0<=age<.75:
            y = 162-int(57*age)
            text("-"+str(n),x+2,y+2,31,INK,center=True)
            text("-"+str(n),x,y,31,IVORY,center=True)

    canvas.fill("#12152c",(0,458,1200,217))
    canvas.fill("#d4ab72",(0,458,1200,2))
    text(p.note,28,474,18 if font(20).size(p.note)[0]>950 else 20)
    pg.draw.rect(canvas,GOLD,(1008,473,54,30),border_radius=5)
    buttons.append((pg.Rect(1005,467,175,47),"Esc"))
    text("Esc",1035,476,16,NIGHT,center=True)
    text("Retreat",1076,475,18,GOLD)
    if p.page=="spell":
        plate(28,518,1144,126,"#202649","#5b83ad")
        from chapter_ui import numbers
        numbers(canvas,680,534,buttons,47)
        text(p.prompt+"    =    "+p.answer+"_",55,530,28,FROST,True)
        text(f"Correct answers deal {p.rune} damage. A miss costs one turn.",55,592,18,MUTED)
        for x,key,hint in [(714,"Enter","Cast"),(894,"Backspace","Edit")]:
            buttons.append((pg.Rect(x,580,174,50),key))
            width = font(16).size(key)[0]+24
            plate(x,585,width,36,MINT,MINT)
            text(key,x+12,591,16,NIGHT)
            text(hint,x+width+13,590,18)
    else:
        choices = [("Slash",f"{p.slash} damage",IVORY),
                   ("Math rune",f"{p.rune} on a correct answer",FROST),
                   ("Guard",f"Block and counter for {p.counter}" if p.counter else "Block incoming damage",GOLD),
                   (f"Potion  x{p.potions}",f"Heal up to {p.heal} HP" if p.potions else "No potions left","#8df2b8")]
        for j,(action,desc,col) in enumerate(choices):
            x = 28+j*289
            buttons.append((pg.Rect(x,519,275,117),str(j+1)))
            plate(x,519,275,117,"#232848",col if p.heavy and j==2 else "#42496d")
            plate(x+16,539,37,37,col,col)
            text(str(j+1),x+34,543,21,NIGHT,center=True)
            text(action,x+67,540,23,col,True)
            text(desc,x+17,590,17,MUTED)
            if p.heavy and j==2:
                canvas.fill(GOLD,(x+8,630,259,3))

