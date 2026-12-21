"""Pip's field animation. One stride runs from heel strike to the same heel's next strike."""
from functools import lru_cache
from math import atan2, cos, pi, sin, tau
from typing import NamedTuple

import pygame as pg


STRIDE = 48
FRAMES = 24
DIRECTIONS = ((1,0),(1,1),(0,1),(-1,1),(-1,0),(-1,-1),(0,-1),(1,-1))
INK = "#231d32"
BLUE = "#365786"
STEEL = "#c5dbea"
GOLD = "#ffd078"
RED = "#932d42"
SCARLET = "#f15747"


class WalkCycle:
    def __init__(self):
        self.distance = 0.0
        self.facing = (0,1)
        self.strength = 0.0

    def advance(self,delta,dt):
        """Advance by actual travel after collision resolution. Return the foot leaving the ground."""
        if not delta:
            self.strength = max(0.0,self.strength-dt/.08)
            return 0
        self.facing = DIRECTIONS[round(atan2(delta.y,delta.x)*8/tau)%8]
        self.strength = min(1.0,self.strength+dt/.055)
        # Start in a passing pose, with the boots close together.
        half = STRIDE/2
        before = int((self.distance+half/2)//half)
        self.distance = (self.distance+delta.length())%STRIDE
        after = int((self.distance+half/2)//half)
        if before==after:
            return 0
        return 1 if after==1 else -1

    def pose(self,paused=False):
        weight = 0 if paused else round(self.strength*4)
        frame = round(self.distance*FRAMES/STRIDE)%FRAMES if weight else 0
        return _pose(self.facing,frame,weight)


class Pose(NamedTuple):
    image: pg.Surface
    pin: tuple

    def draw(self,target,x,y,scale=1):
        """Align the soles to the world position, including Briarbell's perspective."""
        image = self.image if scale==1 else pg.transform.scale_by(self.image,scale)
        left = round(x)-image.get_width()//2
        top = round(y)-round(51*image.get_height()/56)
        target.blit(image,(left,top))
        return left+round(self.pin[0]*scale),top+round(self.pin[1]*scale)


def _step(phase):
    # During support the foot travels backwards at ground speed. The free
    # foot folds up behind the knee, passes the planted boot and reaches out.
    if phase<.5:
        return STRIDE*(.25-phase),0
    t = 2*phase-1
    return STRIDE*(.5*t*t*(3-2*t)-.25),sin(pi*t)


@lru_cache(maxsize=288)
def _pose(facing,frame,weight):
    dx,dy = facing
    if dx<0:
        right = _pose((1,dy),frame,weight)
        return Pose(pg.transform.flip(right.image,True,False),(47-right.pin[0],right.pin[1]))

    s = pg.Surface((48,56),pg.SRCALPHA)
    power = weight/4
    phase = (frame/FRAMES-.25)%1
    turn = cos(tau*phase)*power
    shift = sin(tau*phase)*power
    side = .707 if dx and dy else dx
    # The hips dip just after contact and rise as the planted leg straightens.
    drop = round(power*1.35*cos(2*tau*(phase-.055)))
    cx = 24+round(side*power-shift*(1-side))
    shoulder = 27+drop

    def rect(color,x,y,w,h):
        s.fill(color,(x,y,w,h))

    def poly(color,*points):
        pg.draw.polygon(s,color,points)

    def limb(color,a,b,width):
        pg.draw.line(s,color,a,b,width)
        pg.draw.circle(s,color,b,width//2)

    def leg(sign):
        reach,lift = _step((phase+(.5 if sign>0 else 0))%1)
        reach *= power
        lift *= power
        near = sign<0
        hip = (cx+sign*round(4-2*side),35+drop)
        x = 24+sign*round(4-3*side)+round(reach*side)
        sole = 50+round(reach*dy*(.18 if dx else .26)-lift*5)-(dx and not near)
        knee = (round((x+hip[0])/2+side*(2+4*lift)),round((sole+hip[1])/2-2-lift))
        ankle = (x,sole-3)
        for color,width in ((INK,7),("#695466" if near or not dx else "#48394e",4)):
            limb(color,hip,knee,width)
            limb(color,knee,ankle,width)
        # Cuffed leather boots, with a dark sole and a lit toe.
        toe = x+round(side*2)
        rect(INK,x-3,sole-7,7,7)
        rect("#95513c" if near or not dx else "#713945",x-2,sole-6,5,5)
        rect("#d78951",x-2,sole-6,4,1)
        rect(INK,toe-4,sole-2,9,3)
        rect("#b26442" if near or not dx else "#834344",toe-3,sole-2,7,2)
        rect("#efaa67",toe,sole-2,3,1)

    def cape():
        tail = cx-round(side*(12+6*power)+(1-side)*(2+shift*3))
        hem = 44-round(side*power*6)+round(shift*2)
        width = 10-round(side*4)
        poly(RED,(cx-6,shoulder),(tail-width,hem),(tail,hem-2),
             (tail+width,hem+1),(cx+6,shoulder))
        poly("#cb3745",(cx-4,shoulder),(tail-width+2,hem-2),
             (tail,hem-4),(tail+width-2,hem-1),(cx+3,shoulder))
        poly(SCARLET,(cx-4,shoulder),(tail-width+2,hem-2),(tail-3,hem-6))
        if dy<0:
            x = (tail+cx)//2
            y = (hem+shoulder)//2
            poly(GOLD,(x,y-3),(x+2,y),(x,y+3),(x-2,y))

    def arm(sign):
        # The free hand swings opposite its leg. Keep the blade clear of the visor.
        sword = sign>0
        x = cx+sign*round(8-5*side)
        y = shoulder+(1 if sword else 2)
        hand = x+round(side*(5+4*turn if sword else 2-7*turn))
        wrist = y+9-round(2*abs(turn)+(2 if sword and dx else 0)+sign*turn*dy)
        elbow = (round((x+hand)/2-2*side),y+5)
        for c,w in ((INK,7),(BLUE,4)):
            limb(c,(x,y),elbow,w)
            limb(c,elbow,(hand,wrist),w)
        pg.draw.circle(s,"#667791",(x,y),4)
        pg.draw.circle(s,STEEL,(x,y-1),3)
        rect("#fff3dc",x-2,y-3,3,1)
        if sword:
            h = hand+2
            tip = min(46,h+round(3+side*10-2*turn))
            top = wrist-21+round(5*side)
            poly("#83b8db",(h-1,wrist-3),(tip-2,top+3),(tip,top),(h+2,wrist-3))
            pg.draw.line(s,"#edfcff",(h,wrist-3),(tip,top),2)
            rect(GOLD,h-4,wrist-4,8,2)
        rect(INK,hand-3,wrist-2,6,5)
        rect("#efb389",hand-2,wrist-1,4,3)

    if dy>=0:
        cape()
    leg(1)
    leg(-1)
    if dx:
        arm(1)
    # Tunic, belt and buckle.
    y = shoulder
    w = 9-2*dx
    poly(INK,(cx-w+2,y-2),(cx+w-2,y-2),(cx+w+1,y+14),(cx-w-1,y+14))
    poly("#29365e",(cx-w+3,y),(cx+w-3,y),(cx+w,y+13),(cx-w,y+13))
    poly(BLUE,(cx-w+4,y),(cx+3,y),(cx+1,y+12),(cx-w+2,y+12))
    rect("#6487a7",cx-4,y,2,11)
    rect("#623339",cx-w+2,y+6,2*w-3,3)
    rect(GOLD,cx-2+5*dx,y+6,4,3)
    if not dx:
        arm(1)
    arm(-1)
    if dy<0:
        cape()

    # Helmet, scarf and a plume that trails the turn of the shoulders.
    x = cx+dx
    y = 3+drop
    rect(RED,x-8,y+22,16,4)
    rect(SCARLET,x-7,y+22,14,2)
    tip = x-12-round(side*power*5)
    end = y+8-round(power*(side*3+shift*2))
    poly(RED,(tip,end),(x-8,y+2),(x+1,y),(x+3,y+9),(x-4,y+5))
    poly(SCARLET,(tip,end-1),(x-8,y+1),(x,y),(x+2,y+6),(x-4,y+4))
    pg.draw.ellipse(s,"#667791",(x-10,y+6,20,17))
    pg.draw.ellipse(s,STEEL,(x-9,y+6,15,14))
    rect("#fff3dc",x-5,y+8,3,5)
    rect(GOLD,x-10,y+13,21,2)
    if dy>=0:
        edge = x-10+(9 if not dy else 4*dx)
        rect("#423248",edge,y+15,x+10-edge,7)
        if dy:
            rect("#ffddad",x-3+3*dx,y+17,3,2)
        rect("#ffddad",x+4+2*dx,y+17,3,2)
    else:
        rect("#839ab4",x-8,y+15,16,6)
        rect("#516384",x-6,y+20,13,2)
        for rivet in (-6,0,6):
            rect(STEEL,x+rivet,y+16,2,2)
    return Pose(s,(x-8,y+11))
