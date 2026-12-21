"""Layout, hit testing and touch controls for compact windows."""
import pygame as pg

import chapter_ui as ui
import hd


def canvas_size(size, touch=False):
    """Keep the original desktop composition where its toolbar is readable."""
    w,h = size
    aspect = w/max(1,h)
    if not touch and w>=800 and h>=450 and 1.5<=aspect<=2:
        return (1200,675)
    if h>=w:
        return (600,min(1300,round(600*h/max(1,w))))
    return (960,max(420,min(959,round(960/aspect))))


def cover(source, target, focus=None, scale=pg.transform.scale):
    """Fill a region without stretching it, keeping the focus in the crop."""
    bounds = source.get_rect()
    crop = target.get_rect().fit(bounds)
    crop.center = focus if focus is not None else bounds.center
    crop.clamp_ip(bounds)
    hd.backdrop(target,source.subsurface(crop),scale)
    return crop


def grid(area,count,columns,gap=10):
    """Share a consistent grid between the artwork and its hit regions."""
    rows = (count+columns-1)//columns
    w = (area.w+gap)/columns
    h = (area.h+gap)/rows
    return [pg.Rect(area.x+round(i%columns*w),area.y+round(i//columns*h),
                    round(w)-gap,round(h)-gap) for i in range(count)]


def _wrap(font, msg, width):
    rows = []
    line = ""
    for word in msg.split():
        longer = (line+" "+word) if line else word
        if line and font.size(longer)[0]>width:
            rows.append(line)
            line = word
        else:
            line = longer
    return rows+[line]


class Panel:
    """One logical surface for drawing and input, independent of screen DPI."""
    def __init__(self,surface):
        self.surface = surface
        self.w,self.h = surface.get_size()
        self.tall = self.h>=self.w
        self.buttons = []

    def bind(self,rect,action):
        self.buttons.append((pg.Rect(rect),action))

    def label(self,rect,label,*,size=22,color=ui.PAPER,style="bold",align="center",lines=1):
        box = pg.Rect(rect)
        msg = str(label)
        if not msg or box.w<=0 or box.h<=0:
            return
        size = min(size,max(10,box.h))
        while True:
            font = ui.font(size,style)
            rows = _wrap(font,msg,box.w) if lines>1 and font.size(msg)[0]>box.w else [msg]
            height = font.get_height()
            if (len(rows)<=lines and height*len(rows)<=box.h and
                    all(font.size(row)[0]<=box.w for row in rows)):
                break
            if size<=10:
                rows = [msg]
                break
            if lines==1:
                size = max(10,min(size-1,int(size*min(box.h/height,box.w/max(1,font.size(msg)[0])))))
            else:
                size -= 1
        y = box.centery-height*len(rows)//2
        for row in rows:
            dest = pg.Rect((0,0),font.size(row))
            dest.center = box.centerx,y+height//2
            if align=="left":
                dest.left = box.left
            elif align=="right":
                dest.right = box.right
            if dest.w>box.w or dest.h>box.h:
                image = font.render(row,True,color)
                dest = dest.fit(box)
                self.surface.blit(pg.transform.smoothscale(image,dest.size),dest)
            else:
                ui.text(self.surface,row,dest.x,dest.y,size,color,style)
            y += height

    def button(self,rect,label,action,*,accent=ui.PAPER,active=False,size=22,enabled=True):
        box = pg.Rect(rect)
        edge = accent if active else ui.LINE
        ui.plate(self.surface,*box,edge,"#313957" if active else ui.PANEL)
        if active:
            self.surface.fill(accent,(box.left+10,box.bottom-3,box.w-20,3))
        self.label(box.inflate(-14,-4),label,size=size,color=accent if enabled else "#949cb4")
        if enabled:
            self.bind(box,action)


class Stick:
    """Capture only the finger that began a walk. A second can still interact."""
    def __init__(self):
        self.bounds = pg.Rect(0,0,0,0)
        self.release()

    def release(self):
        self.owner = None
        self.direction = pg.Vector2()

    def handle(self,source,pos,kind):
        if kind==pg.MOUSEBUTTONDOWN and self.owner is None and self.bounds.collidepoint(pos):
            self.owner = source
        if source!=self.owner:
            return False
        if kind==pg.MOUSEBUTTONUP:
            self.release()
        else:
            delta = pg.Vector2(pos)-self.bounds.center
            if delta.length()<self.bounds.w*.08:
                self.direction = pg.Vector2()
            else:
                # Snap near-cardinal drags so narrow paths are easy to follow.
                if abs(delta.x)<abs(delta.y)*.23:
                    delta.x = 0
                if abs(delta.y)<abs(delta.x)*.23:
                    delta.y = 0
                self.direction = delta.normalize()
        return True

    def draw(self,s,center,radius):
        self.bounds = pg.Rect(0,0,radius*2,radius*2)
        self.bounds.center = center
        pg.draw.circle(s,ui.PANEL,center,radius)
        pg.draw.circle(s,ui.LINE,center,radius,2)
        pg.draw.circle(s,ui.INK,center,round(radius*.61))
        for angle in range(0,360,90):
            v = pg.Vector2(0,-1).rotate(angle)
            mid = center+v*radius*.79
            side = v.rotate(90)*radius*.11
            tint = ui.GOLD if self.direction.dot(v)>.5 else ui.MUTED
            pg.draw.lines(s,tint,False,[mid+side,mid+v*radius*.09,mid-side],4)
        thumb = center+self.direction*radius*.52
        pg.draw.circle(s,"#3b4969",thumb,round(radius*.36))
        pg.draw.circle(s,ui.GOLD if self.owner is not None else ui.MUTED,thumb,round(radius*.36),3)
