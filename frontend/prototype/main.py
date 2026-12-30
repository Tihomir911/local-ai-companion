#!/usr/bin/env python3
"""Standalone interactive character prototype. No backend/network required."""
import math
import random
import time
import pygame

W, H, FPS = 560, 680, 60
BG, PANEL, INK = (39, 38, 48), (53, 50, 64), (35, 31, 42)
HAIR, LIGHT, DARK = (174, 169, 190), (218, 213, 227), (112, 106, 128)
SKIN, SHADE = (247, 218, 218), (222, 174, 184)
EYE, STRIPE, PINK = (125, 122, 171), (100, 96, 116), (255, 143, 180)

class App:
    def __init__(self):
        pygame.init()
        pygame.display.set_caption("LOCAL AI COMPANION — prototype")
        self.screen = pygame.display.set_mode((W, H), pygame.RESIZABLE)
        self.clock = pygame.time.Clock()
        self.font = pygame.font.Font(None, 21)
        self.small = pygame.font.Font(None, 17)
        self.start = time.monotonic()
        self.mouse = pygame.Vector2(W / 2, H / 2)
        self.hearts = []
        self.pet = False
        self.pet_time = 0.0
        self.last_heart = 0.0
        self.expression = "neutral"
        self.expression_until = 0.0
        self.blink_until = 0.0
        self.next_blink = 2.0
        self.alive = True

    def now(self):
        return time.monotonic() - self.start

    def text(self, value, pos, color=(220, 212, 230), font=None):
        self.screen.blit((font or self.font).render(value, True, color), pos)

    def heart(self, x, y, scale=1, color=PINK):
        r = max(3, int(7 * scale))
        pts = [(x,y+r),(x-r*1.6,y-r*.4),(x-r*1.4,y-r*1.3),
               (x-r*.5,y-r*1.2),(x,y-r*.5),(x+r*.5,y-r*1.2),
               (x+r*1.4,y-r*1.3),(x+r*1.6,y-r*.4)]
        pygame.draw.polygon(self.screen, color, pts)

    def burst(self, x, y, count=1):
        for _ in range(count):
            self.hearts.append([x+random.uniform(-16,16), y,
                random.uniform(-34,34), random.uniform(-110,-55), 1.0])

    def react(self, name, duration=1.3):
        self.expression, self.expression_until = name, self.now()+duration

    def character(self, t):
        w,h = self.screen.get_size()
        cx = w*.5 + math.sin(t*.72)*5
        cy = h*.405 + math.sin(t*1.55)*4
        turn = math.sin(t*.53)*5
        if self.pet:
            turn += math.sin(t*8)*2
        d = self.mouse-pygame.Vector2(cx,cy)
        gx = max(-8,min(8,d.x/max(1,w)*24))
        gy = max(-5,min(5,d.y/max(1,h)*20))
        open_eye = .12 if t < self.blink_until else 1

        # Chest-up striped sweater and neck.
        top = cy+155
        pygame.draw.ellipse(self.screen, INK, (cx-190,top,380,h-top+100))
        pygame.draw.rect(self.screen, INK, (cx-190,top+55,380,h))
        for i in range(4):
            pygame.draw.rect(self.screen, STRIPE if i%2==0 else (55,52,67),
                (cx-190,top+75+i*58,380,28))
        pygame.draw.rect(self.screen,SKIN,(cx-39,cy+100,78,82),border_radius=20)
        pygame.draw.rect(self.screen,INK,(cx-52,cy+145,104,22),border_radius=8)
        pygame.draw.rect(self.screen,(135,130,148),(cx-8,cy+149,16,13),border_radius=3)

        # Cat ears, face and fluffy hair.
        pygame.draw.polygon(self.screen,INK,[(cx-132,cy-80),(cx-155,cy-205),(cx-54,cy-145)])
        pygame.draw.polygon(self.screen,SHADE,[(cx-119,cy-112),(cx-139,cy-184),(cx-79,cy-145)])
        pygame.draw.polygon(self.screen,INK,[(cx+132,cy-80),(cx+155,cy-205),(cx+54,cy-145)])
        pygame.draw.polygon(self.screen,SHADE,[(cx+119,cy-112),(cx+139,cy-184),(cx+79,cy-145)])
        face=pygame.Rect(cx-128+turn,cy-150,256,285)
        pygame.draw.ellipse(self.screen,INK,face.inflate(7,7))
        pygame.draw.ellipse(self.screen,SKIN,face)
        pygame.draw.ellipse(self.screen,SHADE,(cx-118+turn,cy+55,236,78))

        for ex in (-55,55):
            ex += turn
            ey=cy-15+gy
            pygame.draw.ellipse(self.screen,(255,246,248),(cx+ex-27+gx,ey-17,54,35*open_eye))
            if open_eye>.3:
                pygame.draw.ellipse(self.screen,EYE,(cx+ex-12+gx,ey-13,25,28))
                pygame.draw.ellipse(self.screen,INK,(cx+ex-5+gx,ey-9,12,21))
                pygame.draw.circle(self.screen,(255,255,255),(int(cx+ex+gx),int(ey-7)),4)
            else:
                pygame.draw.arc(self.screen,INK,(cx+ex-25,ey-5,50,16),0,math.pi,3)
            pygame.draw.arc(self.screen,INK,(cx+ex-28,ey-25,56,32),.1,3,3)

        my=int(cy+61)
        if self.expression in ("happy","love"):
            pygame.draw.arc(self.screen,(130,75,91),(cx-15,my-8,30,20),math.pi,math.tau,3)
        elif self.expression=="surprised":
            pygame.draw.ellipse(self.screen,(130,75,91),(cx-7,my-5,14,19))
        elif self.expression=="annoyed":
            pygame.draw.line(self.screen,(130,75,91),(cx-12,my+3),(cx+12,my-1),3)
        else:
            pygame.draw.arc(self.screen,(130,75,91),(cx-12,my-4,24,12),3.3,6.1,2)

        if self.expression in ("blush","happy","love") or self.pet:
            for side in (-1,1):
                pygame.draw.ellipse(self.screen,(239,145,164),(cx+side*75-18,cy+35,36,12))

        pygame.draw.ellipse(self.screen,DARK,(cx-150+turn,cy-178,300,180))
        pygame.draw.ellipse(self.screen,HAIR,(cx-145+turn,cy-185,290,190))
        locks=[
          [(cx-130,cy-95),(cx-150,cy-170),(cx-75,cy-148),(cx-45,cy-72)],
          [(cx-70,cy-115),(cx-65,cy-195),(cx+8,cy-152),(cx+15,cy-65)],
          [(cx+5,cy-120),(cx+55,cy-194),(cx+90,cy-115),(cx+50,cy-60)],
          [(cx+55,cy-100),(cx+140,cy-155),(cx+125,cy-58),(cx+75,cy-40)],
          [(cx-110,cy-40),(cx-155,cy+25),(cx-105,cy+5),(cx-70,cy-45)],
          [(cx+100,cy-45),(cx+150,cy+20),(cx+92,cy+10),(cx+70,cy-40)]]
        for p in locks:
            pygame.draw.polygon(self.screen,HAIR,p)
            pygame.draw.lines(self.screen,DARK,False,p,3)
        pygame.draw.arc(self.screen,LIGHT,(cx-95,cy-160,180,90),.2,2.4,4)
        x,y=int(cx+85),int(cy-102)
        pygame.draw.line(self.screen,INK,(x-10,y-10),(x+10,y+10),6)
        pygame.draw.line(self.screen,INK,(x+10,y-10),(x-10,y+10),6)
        pygame.draw.arc(self.screen,INK,(cx-105,top-25,210,80),0,math.pi,6)
        pygame.draw.circle(self.screen,(185,178,197),(int(cx),int(cy+179)),5)
        pygame.draw.circle(self.screen,(245,239,248),(int(cx+120),int(top+100)),10,2)

    def update(self,dt):
        t=self.now()
        if t>=self.next_blink:
            self.blink_until=t+.13
            self.next_blink=t+random.uniform(2,4.8)
        if self.pet:
            self.pet_time+=dt
            if t-self.last_heart>.16:
                self.burst(self.mouse.x,self.mouse.y-25)
                self.last_heart=t
            if self.pet_time>1:
                self.react("love",1.5)
        elif t>self.expression_until:
            self.expression="neutral"
        for p in self.hearts:
            p[0]+=p[2]*dt; p[1]+=p[3]*dt; p[3]-=10*dt; p[4]-=.8*dt
        self.hearts=[p for p in self.hearts if p[4]>0]

    def draw(self):
        w,h=self.screen.get_size()
        self.screen.fill(BG)
        pygame.draw.circle(self.screen,PANEL,(w//2,int(h*.405)),min(w,h)//2)
        pygame.draw.circle(self.screen,(65,60,76),(w//2,int(h*.405)),min(w,h)//2,2)
        self.character(self.now())
        for x,y,vx,vy,life in self.hearts:
            self.heart(x,y,max(.25,life))
        self.text("LOCAL AI COMPANION", (18,16), font=self.small)
        self.text("click the head • hold + move to pet", (18,38),(160,151,174),self.small)
        status="purr... ♥" if self.pet else ("♡♡♡" if self.expression=="love" else "just chilling")
        self.text(status,(18,h-32),(215,198,222),self.small)
        pygame.display.flip()

    def run(self):
        while self.alive:
            dt=min(self.clock.tick(FPS)/1000,.05)
            w,h=self.screen.get_size()
            for e in pygame.event.get():
                if e.type==pygame.QUIT: self.alive=False
                elif e.type==pygame.MOUSEMOTION:
                    self.mouse.update(e.pos)
                    if self.pet: self.burst(*e.pos)
                elif e.type==pygame.MOUSEBUTTONDOWN and e.button==1:
                    self.mouse.update(e.pos)
                    head=pygame.Rect(w*.5-155,h*.405-185,310,320)
                    if head.collidepoint(e.pos):
                        self.pet=True; self.pet_time=0; self.last_heart=self.now()
                        self.react("blush",1.5)
                    else:
                        self.react("surprised",.8); self.burst(*e.pos, count=2)
                elif e.type==pygame.MOUSEBUTTONUP and e.button==1:
                    if self.pet:
                        self.pet=False
                        self.react("love" if self.pet_time>.25 else "blush",1.6)
                        self.burst(w*.5,h*.405,count=4)
            self.update(dt)
            self.draw()
        pygame.quit()

if __name__=="__main__":
    App().run()
