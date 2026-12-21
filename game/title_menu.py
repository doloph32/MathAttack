"""Briarbell title and options. Mouse and keyboard use the same actions."""
import math
import pygame as pg
import hd
from chapter_ui import text, font, diamond, plate, veil, INK, GOLD, MINT, PAPER, MUTED, LINE
from chimes import Chimes
from menu_music import MenuMusic
from preferences import ACTIONS, CHOICES, DEFAULT_KEYS, available_sizes, managed_display
from title_art import TitleArt
from realm_data import NAMES as REALMS
from realms import unlocked

TABS = ("Audio","Graphics","Video","Keys")
ROWS = (
    (("master","Master volume"),("music","Title music"),("effects","Sound effects"),("chimes","Chimes")),
    (("filter","World scaling"),("particles","Snow & fireflies")),
    (("fullscreen","Display mode"),("width","Window size"),("fps","Frame rate limit")),
    (*ACTIONS.items(),("reset","Restore keys")),
)
HELP = {
    "master":"Adjust the volume of all music and effects.",
    "music":"Set the music volume for the title and options screens.",
    "effects":"Set the volume of bells, rewards and menu sounds.",
    "chimes":"Use F2 during play to turn chimes on or off.",
    "filter":"Choose crisp pixels or softly blended edges for the world.",
    "particles":"Set how many snowflakes and fireflies appear during play.",
    "fullscreen":"Fullscreen uses your monitor's current resolution.",
    "width":"Window size applies in windowed mode.",
    "fps":"A lower limit reduces power use. Movement speed stays the same.",
}
BUTTONS = ("New Game","Continue","Options","Quit")
OK = (pg.K_RETURN,pg.K_KP_ENTER,pg.K_SPACE)
BACK = pg.Rect(916,548,143,47)
CANCEL = pg.Rect(345,385,230,56)
REPLACE = pg.Rect(625,385,230,56)


def menu_rect(i):
    return pg.Rect(83,277+72*i,411,59)


def tab_rect(i):
    return pg.Rect(143+i*233,127,217,49)


def row_rect(tab,i):
    if tab==3:
        return pg.Rect(143+465*(i//5),192+60*(i%5),448,52)
    return pg.Rect(143,201+i*72,916,62)


def bell(s,x,y):
    for dx in (-1,1):
        pg.draw.line(s,GOLD,(x+dx*31,y),(x+dx*129,y),1)
        diamond(s,x+dx*135,y,4,GOLD)
        diamond(s,x+dx*24,y,3,GOLD)
    pg.draw.circle(s,GOLD,(x,y-14),4,2)
    pg.draw.circle(s,GOLD,(x,y-2),11)
    pg.draw.polygon(s,GOLD,[(x-10,y-4),(x+10,y-4),(x+13,y+6),(x-13,y+6)])
    pg.draw.rect(s,GOLD,(x-15,y+7,30,3))
    pg.draw.circle(s,GOLD,(x,y+13),3)
    pg.draw.line(s,PAPER,(x-5,y-8),(x-7,y+1),2)


def icon(s,i,x,y,c):
    if i==0:
        pg.draw.polygon(s,c,[(x-5,y+2),(x+7,y-11),(x+12,y-12),(x+11,y-7),(x-2,y+6)])
        pg.draw.line(s,c,(x-12,y+12),(x,y),3)
        pg.draw.line(s,c,(x-11,y-1),(x+1,y+11),3)
    elif i==1:
        for j in (-1,1):
            pg.draw.lines(s,c,True,[(x,y-7),(x+j*12,y-10),(x+j*12,y+7),(x,y+10)],2)
    elif i==2:
        for j in range(8):
            v = pg.Vector2(13,0).rotate(j*45)
            pg.draw.line(s,c,(x,y),v+(x,y),4)
        pg.draw.circle(s,c,(x,y),10)
        pg.draw.circle(s,INK,(x,y),5)
    else:
        pg.draw.lines(s,c,False,[(x+2,y-11),(x-10,y-11),(x-10,y+11),(x+2,y+11)],2)
        pg.draw.line(s,c,(x-2,y),(x+11,y),2)
        pg.draw.lines(s,c,False,[(x+5,y-6),(x+11,y),(x+5,y+6)],2)

def keycap(s, x, y, name, color=MUTED):
    width = max(32,font(15,"bold").size(name)[0]+20)
    r = pg.Rect(x,y,width,29)
    pg.draw.rect(s,"#080e21",r.move(0,3),border_radius=6)
    pg.draw.rect(s,"#25304d",r,border_radius=6)
    pg.draw.rect(s,LINE,r,1,6)
    text(s,name,r.centerx,y+4,15,color,"bold",True)
    return width


def guides(s, x, y, pairs):
    for key, desc in pairs:
        x += keycap(s,x,y,key)+9
        text(s,desc,x,y+3,16,MUTED,"bold")
        x += font(16,"bold").size(desc)[0]+23


def tab_symbol(s, n, x, y, c):
    if n==0:
        for i,h in enumerate((4,8,13,6,9)):
            pg.draw.line(s,c,(x-10+i*5,y-h),(x-10+i*5,y+h),3)
    elif n==1:
        pg.draw.circle(s,c,(x-6,y-7),4)
        pg.draw.polygon(s,c,[(x-14,y+9),(x-5,y-2),(x,y+3),
                             (x+5,y-9),(x+15,y+9)])
    elif n==2:
        pg.draw.rect(s,c,(x-13,y-10,26,18),2,3)
        s.fill(c,(x-1,y+8,3,3))
        s.fill(c,(x-7,y+11,15,2))
    else:
        pg.draw.rect(s,c,(x-14,y-9,29,20),2,3)
        for dx in (-9,-3,3,9):
            for dy in (-5,0):
                s.fill(c,(x+dx-1,y+dy,3,2))
        s.fill(c,(x-6,y+5,13,2))


def chevron(s, x, y, direction, c):
    pg.draw.lines(s,c,False,[(x-4*direction,y-7),(x+3*direction,y),
                             (x-4*direction,y+7)],3)


def progress(s,level,available):
    for j in range(8):
        x = 117+49*j
        if j:
            s.fill(GOLD if j<available else LINE,(x-42,587,35,2))
        diamond(s,x,588,8 if j+1==level else 5,GOLD if j<available else LINE)
        if j+1==level:
            diamond(s,x,588,4,INK)

class Title:
    def __init__(self,settings):
        self.prefs = settings
        self.art = TitleArt()
        self.music = MenuMusic()
        self.chimes = Chimes()
        self.prefs.apply_sound(self.chimes)
        self.page = "home"
        self.selected = self.tab = self.row = 0
        self.capture = self.drag = self.replace = False
        self.has_file = self.can_resume = False
        self.message = self.preview = ""
        self.level = self.available = 0
        self.t = 0
        self.shade = pg.Surface((1200,675),pg.SRCALPHA)
        self.options_shade = None
        for x in range(720):
            alpha = int(166*(1-(x/720)**2))
            self.shade.fill((8,11,33,alpha),(x,0,1,675))
        for y in range(545,675):
            self.shade.fill((8,11,33,round(154*(y-545)/130)),(0,y,1200,1))

    def refresh(self,exists,saved,error=None):
        self.has_file = exists
        self.can_resume = saved is not None
        self.selected = 1 if self.can_resume else 0
        self.page = "home"
        self.message = error or self.prefs.error
        self.level = self.available = 0
        if saved:
            self.level = saved.patrol.level
            self.available = unlocked(saved)
            place = REALMS[self.level-1]
            self.preview = f"Level {self.level}   /   {place}    ·    {saved.travel.coins} crowns"
        else:
            self.preview = "Save unavailable" if exists else "No saved adventure yet"

    def update(self,dt):
        self.t += dt
        self.music.update(self.prefs.volume("music"))

    def select(self,i):
        if i != self.selected:
            self.chimes.play(71)
            self.selected = i

    def choose(self):
        if self.selected==1 and not self.can_resume:
            return
        self.chimes.play(74,81)
        self.message = ""
        if self.selected==0:
            if self.has_file:
                self.page = "confirm"
                self.replace = False
            else:
                return "new"
        elif self.selected==1:
            return "continue"
        elif self.selected==2:
            self.page = "options"
            self.row = 0
        else:
            return "quit"

    def close_options(self):
        self.prefs.save()
        self.page = "home"
        self.message = self.prefs.error
        self.capture = self.drag = False
        self.chimes.play(71)

    def change_tab(self,index):
        self.tab = index%4
        self.row = 0
        self.drag = self.capture = False
        self.message = ""
        self.chimes.play(69)

    def change(self,direction=1,mouse_x=None):
        name,_ = ROWS[self.tab][self.row]
        self.message = ""
        if self.tab==3:
            if name=="reset":
                self.prefs.keys.update(DEFAULT_KEYS)
                self.message = "Default keys restored."
            else:
                self.capture = True
            return
        v = self.prefs.values
        if name in ("width","fullscreen") and managed_display():
            self.message = "Your device controls the display size."
            return
        if name=="width" and v["fullscreen"]:
            self.message = "Choose Windowed to change the window size."
            return
        if name in ("master","music","effects"):
            value = v[name]+direction*5 if mouse_x is None else round((mouse_x-557)/16.5)*5
            v[name] = min(100,max(0,value))
        else:
            values = [w for w,h in available_sizes()] if name=="width" else CHOICES[name]
            v[name] = values[(values.index(v[name])+direction)%len(values)]
        if self.tab==0:
            self.prefs.apply_sound(self.chimes)
            if name!="music" and not self.drag:
                self.chimes.play(76)
        if name in ("width","fullscreen"):
            return "video"

    def key(self,e):
        k = e.key
        if self.page=="home":
            if k in (pg.K_UP,pg.K_w,pg.K_DOWN,pg.K_s,pg.K_TAB):
                step = -1 if k in (pg.K_UP,pg.K_w) else 1
                i = (self.selected+step)%4
                if i==1 and not self.can_resume:
                    i += step
                self.select(i)
            elif k in OK:
                return self.choose()
            elif k==pg.K_ESCAPE:
                self.select(3)
            return
        if self.page=="confirm":
            if k==pg.K_ESCAPE:
                self.page = "home"
            elif k in (pg.K_LEFT,pg.K_RIGHT,pg.K_TAB):
                self.replace = not self.replace
            elif k in OK:
                self.page = "home"
                if self.replace:
                    return "new"
            return
        if self.capture:
            if k==pg.K_ESCAPE:
                self.capture = False
                self.message = ""
            elif self.prefs.bind(ROWS[3][self.row][0],k):
                self.capture = False
                self.message = "Key assigned. Shared keys swap places."
                self.chimes.play(76)
            else:
                self.message = "Choose A to Z. R is reserved for restart. Esc cancels."
            return
        if k==pg.K_ESCAPE:
            self.close_options()
        elif k==pg.K_TAB:
            self.change_tab(self.tab+(-1 if getattr(e,"mod",0)&pg.KMOD_SHIFT else 1))
        elif k in (pg.K_UP,pg.K_DOWN):
            self.row = (self.row+(1 if k==pg.K_DOWN else -1))%len(ROWS[self.tab])
            self.message = ""
        elif k in (pg.K_LEFT,pg.K_RIGHT):
            if self.tab==3:
                self.row = (self.row+5)%10
            else:
                return self.change(1 if k==pg.K_RIGHT else -1)
        elif k in OK:
            return self.change()

    def pointer(self,event,pos):
        click = event.type==pg.MOUSEBUTTONDOWN and event.button==1
        if event.type==pg.MOUSEBUTTONUP:
            if self.drag:
                self.drag = False
                self.chimes.play(76)
            return
        if not click and event.type!=pg.MOUSEMOTION:
            return
        if self.page=="home":
            for i in range(4):
                if menu_rect(i).collidepoint(pos) and (i!=1 or self.can_resume):
                    self.select(i)
                    if click:
                        return self.choose()
        elif self.page=="confirm":
            for r in (CANCEL,REPLACE):
                if r.collidepoint(pos):
                    self.replace = r==REPLACE
                    if click:
                        self.page = "home"
                        if self.replace:
                            return "new"
        elif BACK.collidepoint(pos) and click:
            self.close_options()
        elif self.drag:
            if pos[0]>=0:
                self.change(mouse_x=pos[0])
        elif not self.capture:
            for i in range(4):
                if tab_rect(i).collidepoint(pos) and click:
                    self.change_tab(i)
                    return
            for i in range(len(ROWS[self.tab])):
                if row_rect(self.tab,i).collidepoint(pos):
                    if self.row!=i:
                        self.message = ""
                    self.row = i
                    if click:
                        if self.tab==0 and i<3 and 540<=pos[0]<=900:
                            self.drag = True
                            self.change(mouse_x=pos[0])
                        else:
                            return self.change(-1 if pos[0]<620 else 1)

    def draw(self,s):
        self.art.draw(s,self.t,self.prefs.density)
        if self.page=="options":
            if self.options_shade is None:
                self.options_shade = self.shade.copy()
                veil(self.options_shade)
            hd.title_shade(s,self.options_shade)
            self.options(s)
            return
        hd.title_shade(s,self.shade)
        bell(s,288,71)
        text(s,"Briarbell",291,98,87,INK,"title",True)
        text(s,"Briarbell",288,93,87,PAPER,"title",True)
        text(s,"T H E   E I G H T   R E A L M S",288,201,19,GOLD,"bold",True)
        for sign in (-1,1):
            diamond(s,288+sign*151,215,5,GOLD)
        for i,name in enumerate(BUTTONS):
            r = menu_rect(i)
            selected = self.selected==i
            disabled = i==1 and not self.can_resume
            tint = "#8790a6" if disabled else GOLD if selected else PAPER
            plate(s,*r,GOLD if selected else "#465371","#2a3049" if selected else INK)
            if selected:
                diamond(s,61+int(3*math.sin(self.t*4)),r.centery,8,GOLD)
                s.fill(GOLD,(r.left+2,r.top+10,3,r.h-20))
                chevron(s,466,r.centery,1,GOLD)
            icon(s,i,118,r.centery,tint)
            text(s,name,154,r.top+13,23,tint,"title")
            if i==1 and self.can_resume:
                text(s,f"LEVEL {self.level}",393,r.top+18,16,MINT,"bold",True)
        if self.message:
            size = 16
            while size>12 and font(size,"bold").size(self.message)[0]>526:
                size -= 1
            text(s,self.message,288,573,size,GOLD,"bold",True)
        else:
            progress(s,self.level,self.available)
            text(s,self.preview,288,555,16,PAPER if self.can_resume else MUTED,"bold",True)
        guides(s,91,617,(("↑ ↓","Choose"),("Enter","Select"),("Click","Open")))
        if self.page=="confirm":
            veil(s,over_ui=True)
            plate(s,239,166,722,343,GOLD)
            text(s,"Start a new adventure?",600,205,34,PAPER,"title",True)
            text(s,"Starting over will replace your saved game.",600,269,21,MUTED,"body",True)
            text(s,self.preview,600,314,18,GOLD,"bold",True)
            for r,caption,selected in ((CANCEL,"Cancel",not self.replace),(REPLACE,"Start over",self.replace)):
                plate(s,*r,GOLD if selected else LINE,"#30304a" if selected else INK)
                text(s,caption,r.centerx,r.y+12,21,GOLD if selected else PAPER,"bold",True)

    def options(self,s):
        plate(s,105,46,990,583,"#8b8174")
        text(s,"Options",145,64,35,PAPER,"title")
        guides(s,689,77,(("Tab","Switch category"),("Esc","Save & back")))
        for i,name in enumerate(TABS):
            r = tab_rect(i)
            tint = GOLD if self.tab==i else MUTED
            plate(s,*r,GOLD if self.tab==i else LINE,"#2d3452" if self.tab==i else INK)
            tab_symbol(s,i,r.left+38,r.centery,tint)
            text(s,name,r.centerx+11,r.y+9,20,tint,"bold",True)
            if i==self.tab:
                s.fill(GOLD,(r.left+18,r.bottom-3,r.width-36,3))
        for i,(name,title) in enumerate(ROWS[self.tab]):
            r = row_rect(self.tab,i)
            active = self.row==i
            automatic = name in ("width","fullscreen") and managed_display()
            disabled = automatic or (name=="width" and self.prefs.values["fullscreen"])
            c = GOLD if active else "#9298b0" if disabled else PAPER
            pg.draw.rect(s,"#303651" if active else "#202842",r,border_radius=7)
            if active:
                pg.draw.rect(s,GOLD,r,1,7)
                diamond(s,r.x+21,r.centery,5,GOLD)
            text(s,title,r.x+40,r.centery-14,19,c,"bold")
            if self.tab==3:
                value = "Enter" if name=="reset" else "Press key" if active and self.capture else self.prefs.keys[name]
                keycap(s,r.right-111,r.centery-15,value,GOLD if active else MINT)
                continue
            val = self.prefs.values[name]
            if name in ("master","music","effects"):
                for n in range(20):
                    tint = (GOLD if active else MINT) if n*5<val else LINE
                    pg.draw.rect(s,tint,(558+round(n*16.5),r.centery-5,13,10),border_radius=2)
                marker = 557+round(330*val/100)
                pg.draw.rect(s,INK,(marker-5,r.centery-14,11,28),border_radius=4)
                pg.draw.rect(s,c,(marker-3,r.centery-12,7,24),border_radius=3)
                text(s,f"{val}%",978,r.centery-14,19,c,"bold",True)
            elif name=="chimes":
                pg.draw.rect(s,MINT if val else LINE,(752,r.centery-12,56,24),border_radius=12)
                pg.draw.circle(s,INK,(795 if val else 766,r.centery),9)
                text(s,"On" if val else "Off",978,r.centery-14,19,c,"bold",True)
            else:
                if automatic:
                    val = "Automatic"
                elif name=="fullscreen":
                    val = "Fullscreen" if val else "Windowed"
                elif name=="width":
                    val = "Desktop" if disabled else f"{val} × {val*9//16}"
                elif name=="fps":
                    val = f"{val} FPS"
                if not disabled:
                    chevron(s,558,r.centery,-1,c)
                    chevron(s,1010,r.centery,1,c)
                text(s,str(val),782,r.centery-14,20,MUTED if disabled else MINT,"bold",True)
        if self.tab==1:
            # Render a live sample of the same scaling and density options as the game.
            sample = self.art.frame.subsurface(212,82,264,44)
            hd.backdrop(s.subsurface(143,345,916,151),sample,self.prefs.scale)
            pg.draw.rect(s,LINE,(143,345,916,151),1)
        current = ROWS[self.tab][self.row][0]
        tip = HELP.get(current,"Enter changes a key. Choose A to Z except R. Duplicate keys swap.")
        if current in ("width","fullscreen") and managed_display():
            tip = "Your device controls the display size."
        if self.capture:
            tip = "Press a letter to bind the action, or Esc to cancel."
        text(s,self.message or tip,146,502,17,MINT,"bold")
        adjust = (("Arrows","Choose"),("Enter","Rebind")) if self.tab==3 else (("↑ ↓","Select"),("← →","Adjust"))
        guides(s,146,557,adjust)
        plate(s,*BACK,GOLD,"#30304a")
        text(s,"Done",BACK.centerx,BACK.y+8,20,GOLD,"bold",True)
