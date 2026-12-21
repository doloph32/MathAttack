"""Hand-drawn pixel silhouettes of the guardians beyond Frostfall."""
from functools import lru_cache
from math import cos, sin, tau

import pygame as pg

INK = "#191731"
GOLD = "#ffc163"
WHITE = "#fff1c8"
MINT = "#7af5cc"
ROSE = "#fd7692"
SKY = "#7ce5ff"
PALETTES = {
    3: ("#51bd85", "#9fe865", "#d784cb", "#56bab7"),
    4: ("#f7695f", "#49bddc", "#cc82db", "#39d3bc"),
    5: ("#3188ba", "#ef9933", "#5961a3", "#efaf49"),
    6: ("#934744", "#f96437", "#a44c45", "#d25b39"),
    7: ("#bc786b", "#e1ac55", "#8062d0", "#885ea7"),
    8: ("#95e2ed", "#edb96a", "#b2a7f6", "#fff0ae"),
}


@lru_cache(maxsize=24)
def guardian(level, index):
    image = pg.Surface((54,54), pg.SRCALPHA)
    c = pg.Color(PALETTES[level][index])
    shade, light = c.lerp(INK,.55), c.lerp("#ffffff",.46)

    def poly(color,*pts):
        pg.draw.polygon(image,color,pts)

    def oval(color,x,y,w,h):
        pg.draw.ellipse(image,color,(x,y,w,h))

    def disc(color,x,y,r):
        pg.draw.circle(image,color,(x,y),r)

    def line(color,a,b,w=1):
        pg.draw.line(image,color,a,b,w)

    def gem(x,y,r,color=GOLD):
        poly(color,(x-r,y),(x,y-r-1),(x+r,y),(x,y+r+1))
        poly(WHITE,(x-r,y),(x,y-r),(x,y))

    def shell(x,y,w,h):
        oval(INK,x,y,w,h)
        oval(shade,x+1,y+1,w-2,h-2)
        oval(c,x+2,y+1,w-5,h-5)
        oval(light,x+w//5,y+3,w//3,3)

    def mask(y,glow=WHITE,gap=6):
        oval(INK,13,y-6,26,14)
        for x in (25-gap,25+gap):
            oval(glow,x-2,y-3,4,6)
            image.fill("white",(x-1,y-3,2,2))

    def wheel(x,y,r):
        for j in range(8):
            a = j*tau/8
            line(GOLD,(x,y),(round(x+r*cos(a)),round(y+r*sin(a))),3)
        for width,color in [(r-2,INK),(r-3,GOLD),(r-5,shade),(2,WHITE)]:
            disc(color,x,y,width)

    def feathers(color):
        for sign in (-1,1):
            for j in range(4):
                x = 27+sign*(26-j*2)
                y = 5+j*9
                poly(color,(27+7*sign,23),(x,y),(x-sign*2,y+7),(27+11*sign,38))
                line(GOLD,(x,y),(x-sign*4,y+9))

    def crown(y):
        poly(GOLD,(14,y),(11,y-10),(20,y-6),(26,y-13),(32,y-6),(41,y-10),(38,y))
        line(WHITE,(14,y),(38,y))
        gem(26,y-5,3,ROSE)

    # A matching silhouette on either side frames the face.
    for sign in (-1,1):
        def side(color,*points):
            poly(color,*[(27+dx*sign,y) for dx,y in points])

        def stroke(color,points,width=2):
            pg.draw.lines(image,color,False,[(27+dx*sign,y) for dx,y in points],width)

        if (level,index) in ((3,0),(3,2),(4,0),(5,0),(5,2),(6,0),(6,2),(7,0),(8,1),(8,2)):
            oval(INK,22+sign*8,40,10,11)
            oval(shade,23+sign*8,42,7,7)
            line(GOLD,(22+sign*8,48),(28+sign*8,48))
        if (level,index) in ((5,2),(6,0),(8,1),(5,3)):
            side(INK,(5,18),(17,5),(20,24),(10,30))
            side(c,(6,18),(16,9),(17,22),(10,28))
            side(ROSE,(10,18),(15,14),(14,23))
        if (level,index)==(3,1):
            for y in (17,35):
                shell(17+sign*16,y-9,19,20)
                gem(27+sign*17,y,4,ROSE)
            stroke(INK,[(3,21),(6,9),(11,5)])
            disc(GOLD,27+sign*11,5,2)
        if level==3 and index in (2,3):
            if index==3:
                stroke(GOLD,[(7,24),(18,17),(21,6),(18,2)],3)
                stroke(GOLD,[(15,18),(13,5)])
                stroke(GOLD,[(20,13),(25,10),(25,5)])
                for dx,y in [(13,5),(24,7),(18,2)]:
                    disc(MINT,27+sign*dx,y,2)
                side(shade,(5,24),(24,20),(22,27),(8,32))
                side(light,(6,25),(21,23),(17,27))
            else:
                side(shade,(10,26),(23,11),(17,32))
                side(c,(12,27),(21,15),(17,28))
            side(INK,(9,24),(21,40),(16,49),(5,41))
            side(shade,(7,28),(20,40),(16,45),(8,41))
        if (level,index)==(4,0):
            stroke(shade,[(11,34),(19,37),(23,29)],4)
            side(c,(15,20),(20,25),(25,17),(26,28),(20,33),(14,30))
            stroke(light,[(15,20),(15,29),(18,30)])
            for j in (0,5):
                stroke(c,[(12,38+j),(20,36+j),(25,40+j)])
        if (level,index)==(4,1):
            side(shade,(4,25),(26,12),(25,26),(11,43),(4,41))
            side(c,(5,25),(25,14),(21,28),(10,36))
            gem(27+sign*17,25,3,MINT)
        if level==4 and index in (2,3):
            for j in (0,9):
                x = 5+j
                stroke(shade,[(x,31),(x+2,42),(x+8,45),(x+10,39)],6)
                stroke(light,[(x,31),(x+2,41),(x+7,43),(x+10,39)])
            if index==3:
                side(shade,(10,28),(25,14),(23,28),(26,34),(13,33))
                side(MINT,(10,28),(22,19),(19,28),(24,32),(12,32))
                stroke(ROSE,[(9,24),(17,16),(17,6)],3)
                stroke(ROSE,[(16,14),(22,11),(23,7)])
        if level in (5,7) and index==0:
            for j in range(3):
                stroke(GOLD,[(9,23+7*j),(18,20+7*j),(23,24+8*j)])
        if (level,index)==(6,1):
            side(ROSE,(5,24),(26,5),(23,19),(18,18),(23,31),(8,35))
            side(GOLD,(7,25),(23,10),(18,18),(12,22),(19,29),(9,30))
        if level==6 and index>=2:
            shell(19+18*sign,22,16,17)
            shell(20+18*sign,33,14,16)
            stroke(GOLD,[(17,24),(20,28),(16,33)])
            if index==3:
                side(INK,(8,17),(19,2),(20,16),(10,24))
                side(GOLD,(9,16),(17,7),(17,15),(11,21))
        if level==7 and index>=2:
            side(shade,(7,20),(22,48),(6,46))
            wheel(27+sign*18,33,8)
        if (level,index)==(8,2):
            side(GOLD,(5,29),(22,16),(20,29),(9,36))
            side(WHITE,(9,29),(20,20),(19,27),(10,32))

    if level==3:
        if index==0:
            shell(13,25,28,21)
            mask(35,MINT)
            oval(INK,5,9,44,22)
            oval(c,6,10,42,19)
            oval(light,11,11,26,10)
            for x,y,r in [(14,22,3),(25,16,4),(38,21,3)]:
                disc(WHITE,x,y,r)
            poly(MINT,(24,11),(28,3),(39,1),(34,8))
        elif index==1:
            oval(shade,20,17,14,27)
            mask(26,GOLD)
            gem(26,37,3)
        elif index==2:
            shell(12,15,31,32)
            for x in (20,33):
                disc(WHITE,x,27,7)
                disc(INK,x-1,27,5)
                disc(GOLD,x-2,26,2)
            gem(26,33,3)
            for x in (20,26,32):
                gem(x,40,2)
        else:
            poly(INK,(10,24),(27,12),(44,24),(37,38),(27,52),(17,39))
            poly(c,(11,24),(27,14),(43,24),(36,37),(27,50),(18,38))
            poly(light,(20,32),(34,32),(27,48))
            mask(29,MINT)
            gem(26,19,4)
            oval(INK,21,37,10,6)
    if level==4:
        if index==0:
            shell(11,22,32,23)
            mask(34)
            for x in (19,32):
                disc(INK,x,22,4)
                disc(GOLD,x-1,21,2)
        elif index==1:
            shell(14,18,26,25)
            mask(29,SKY)
            pg.draw.lines(image,shade,False,[(26,39),(32,47),(39,44),(42,37)],3)
        elif index==2:
            shell(9,7,35,32)
            mask(27,WHITE)
            gem(26,14,4,SKY)
        else:
            shell(11,15,32,27)
            mask(27,ROSE)
            oval(light,14,31,23,11)
            for x in (20,28):
                disc(INK,x,35,2)
            gem(26,17,5)
            for x in (17,34):
                poly(WHITE,(x,38),(x+3,38),(x+1,44))
    if level==5:
        if index==0:
            shell(11,11,32,34)
            mask(24,GOLD)
            line(GOLD,(26,31),(26,45),2)
            gem(26,16,5)
        elif index==1:
            for j in range(3):
                shell(6+j*3,40-6*j,40-j*6,11)
            shell(9,6,35,31)
            oval(shade,15,9,22,26)
            mask(23,MINT)
            gem(26,12,4)
            line(ROSE,(25,30),(25,35))
        else:
            poly(shade,(15,22),(38,22),(47,48),(6,48))
            if index==3:
                for y in range(26,48,4):
                    line(SKY,(8,y),(44,y),2)
                crown(14)
            shell(11,12,31,28)
            mask(24,GOLD)
            gem(26,16,3,SKY)
            poly(INK,(21,33),(30,33),(25,37))
            gem(26,43,4,SKY)
    if level==6:
        if index==1:
            poly(GOLD,(15,28),(37,25),(39,47),(33,43),(26,52),(24,43),(14,45))
            poly(c,(15,17),(24,4),(27,11),(34,7),(39,19),(35,38),(24,44),(14,31))
            mask(24,GOLD)
            gem(25,30,4)
        else:
            if index>=2:
                shell(12,19,29,32)
                gem(26,39,6,ROSE)
                gem(26,39,3,GOLD)
                shell(13,8,27,25)
                mask(22,GOLD)
                line(GOLD,(17,15),(36,15),2)
            else:
                shell(10,16,34,30)
                mask(30,GOLD)
                gem(26,18,5,ROSE)
                oval(INK,20,37,10,5)
    if level==7:
        if index==0:
            wheel(26,29,20)
            mask(28,GOLD)
        elif index==1:
            feathers(c)
            wheel(26,29,15)
            mask(29,MINT)
        else:
            poly(INK,(12,22),(38,22),(41,49),(10,49))
            poly(c,(15,24),(37,24),(39,48),(13,48))
            if index==3:
                wheel(26,22,21)
                disc(WHITE,26,22,13)
                for j in range(12):
                    a = j*tau/12
                    disc(INK,26+round(11*cos(a)),22+round(11*sin(a)),1)
                pg.draw.lines(image,INK,False,[(19,17),(26,22),(32,15)],2)
                disc(ROSE,26,22,2)
                crown(13)
            else:
                mask(26,SKY)
                poly(shade,(5,21),(23,2),(36,7),(44,21))
                line(GOLD,(6,21),(44,21),2)
            wheel(26,42,8)
    if level==8:
        if index==0:
            feathers(c)
            disc(shade,27,29,15)
            disc(c,27,27,13)
            mask(28,SKY)
        elif index==1:
            for i in range(12):
                a=i*tau/12
                disc(c,26+round(15*cos(a)),27+round(14*sin(a)),7)
            shell(12,15,28,28)
            mask(26,GOLD)
            oval(WHITE,17,32,17,8)
            disc(INK,25,34,3)
        elif index==2:
            shell(12,22,29,23)
            shell(13,6,26,25)
            mask(22,SKY)
            gem(25,12,5)
            gem(25,37,4)
            line(WHITE,(6,11),(6,44),3)
            line(GOLD,(1,36),(11,36),3)
        else:
            feathers(WHITE)
            poly(INK,(15,20),(39,20),(44,51),(9,51))
            poly("#9376c3",(18,22),(36,22),(40,49),(13,49))
            poly(GOLD,(13,30),(26,51),(39,30),(26,39))
            mask(23,SKY)
            crown(18)
            gem(26,34,5,SKY)
            # The seraph's sunblade points up until the eighth chime.
            poly(INK,(4,41),(1,17),(4,10),(8,17),(8,41))
            poly(SKY,(4,38),(2,17),(4,12),(7,17),(6,38))
            line(WHITE,(4,16),(4,35))
            line(GOLD,(0,38),(12,38),2)
            gem(6,42,3)
        if index in (0,3):
            pg.draw.ellipse(image,GOLD,(10,0,32,8),2)
    return image.subsurface(image.get_bounding_rect()).copy()

