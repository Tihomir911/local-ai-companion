#!/usr/bin/env python3
"""Layer-rigged Ludo desktop character prototype."""
from __future__ import annotations
import io, json, math, random, time, zipfile
from pathlib import Path
import pygame

W, H, FPS = 760, 820, 60
ROOT = Path(__file__).resolve().parent
ASSET_ARCHIVE = ROOT / "assets" / "ludo_layers.zip"
BG, TEXT, MUTED, PINK = (31,29,39), (218,211,226), (155,148,171), (242,150,184)

def load_character():
    if not ASSET_ARCHIVE.exists():
        raise FileNotFoundError(f"Character archive not found: {ASSET_ARCHIVE}")
    with zipfile.ZipFile(ASSET_ARCHIVE) as archive:
        manifest_name = next(n for n in archive.namelist() if n.lower().endswith("layers.json"))
        manifest = json.loads(archive.read(manifest_name).decode("utf-8-sig"))
        records = sorted(manifest["layers"], key=lambda item: item["z_index"], reverse=True)
        layers, canvas_size = [], (manifest["width"], manifest["height"])
        for record in records:
            if record["role"] == "background":
                continue
            image = pygame.image.load(io.BytesIO(archive.read(record["file"])), record["file"]).convert_alpha()
            if image.get_size() != canvas_size:
                raise RuntimeError(f"Canvas mismatch: {record['file']}")
            layers.append({"name":Path(record["file"]).stem, "role":record["role"], "image":image})
    return canvas_size, layers

def rotated_about(image, angle, pivot):
    if abs(angle) < .001:
        return image, image.get_rect()
    rotated = pygame.transform.rotate(image, angle)
    center = pygame.Vector2(image.get_rect().center)
    offset = center - pygame.Vector2(pivot)
    offset.rotate_ip(-angle)
    target_center = pygame.Vector2(pivot) + offset
    return rotated, rotated.get_rect(center=(round(target_center.x), round(target_center.y)))

class App:
    def __init__(self):
        pygame.init()
        pygame.display.set_caption("LOCAL AI COMPANION — Ludo layer rig")
        self.screen = pygame.display.set_mode((W,H), pygame.RESIZABLE)
        self.clock, self.small = pygame.time.Clock(), pygame.font.Font(None,18)
        self.started = time.monotonic()
        self.canvas_size, self.layers = load_character()
        self.pivot = (600,755)
        self.pet, self.pet_started, self.last_heart = False, 0.0, 0.0
        self.expression, self.expression_until = "neutral", 0.0
        self.hearts, self.mouse = [], pygame.Vector2(W/2,H/2)
        self.alive = True

    def now(self): return time.monotonic()-self.started
    def react(self,state,duration=1.5):
        self.expression, self.expression_until = state, self.now()+duration
    def burst(self,x,y,count=1):
        for _ in range(count):
            self.hearts.append([x+random.uniform(-18,18),y,random.uniform(-30,30),random.uniform(-100,-55),1.0])

    def update(self,dt):
        t=self.now()
        if self.pet:
            if t-self.last_heart>.22:
                self.burst(*self.mouse); self.last_heart=t
            if t-self.pet_started>.65: self.expression="love"
        elif t>self.expression_until: self.expression="neutral"
        for h in self.hearts:
            h[0]+=h[2]*dt; h[1]+=h[3]*dt; h[3]-=8*dt; h[4]-=.75*dt
        self.hearts=[h for h in self.hearts if h[4]>0]

    def motion(self,role,t):
        turn=math.sin(t*.72)*5.0+math.sin(t*1.31)*1.2
        nod=math.sin(t*.91+.4)*2.2
        if self.pet:
            turn+=math.sin(t*5.8)*2.0
            nod+=math.sin(t*7.0)*1.4
        if role=="cat_ear":
            return turn*.72+math.sin(t*2.1)*2.2,(0,math.sin(t*2.1)*2)
        if role in {"front_hair","hair_detail"}:
            return turn*1.12+math.sin(t*1.8)*1.0,(math.sin(t*1.6)*2,nod)
        if role=="side_hair":
            return turn*.82+math.sin(t*1.4+1)*1.4,(math.sin(t*1.5+1)*2,nod*.5)
        if role=="eye":
            return turn,(0,0)
        if role in {"facial_feature","head_base","accessory"}:
            return turn,(0,nod)
        return 0.0,(0,0)

    def draw(self):
        t=self.now(); self.screen.fill(BG)
        sw,sh=self.screen.get_size()
        scale=min(sw*.82/self.canvas_size[0],sh*.84/self.canvas_size[1])
        ox=(sw-self.canvas_size[0]*scale)/2
        oy=(sh-self.canvas_size[1]*scale)/2+math.sin(t*1.3)*2
        pivot=pygame.Vector2(self.pivot)
        for layer in self.layers:
            angle,(dx,dy)=self.motion(layer["role"],t)
            rotated,rect=rotated_about(layer["image"],angle,self.pivot)
            center=pygame.Vector2(rect.center)
            target=(ox+center.x*scale+dx*scale,oy+center.y*scale+dy*scale)
            size=(max(1,round(rotated.get_width()*scale)),max(1,round(rotated.get_height()*scale)))
            scaled=pygame.transform.smoothscale(rotated,size)
            self.screen.blit(scaled,scaled.get_rect(center=(round(target[0]),round(target[1]))))
        for x,y,vx,vy,life in self.hearts:
            r=max(3,int(7*life))
            pts=[(x,y+r),(x-r*1.5,y-r*.2),(x-r*1.35,y-r*1.2),(x-r*.5,y-r*1.25),(x,y-r*.5),(x+r*.5,y-r*1.25),(x+r*1.35,y-r*1.2),(x+r*1.5,y-r*.2)]
            pygame.draw.polygon(self.screen,PINK,pts)
        hint=self.small.render("click the head  •  hold + move to pet  •  Esc to close",True,MUTED)
        status=self.small.render("purr... ♥" if self.pet else ("♡♡♡" if self.expression=="love" else "idle"),True,(225,195,220))
        self.screen.blit(hint,(18,18)); self.screen.blit(status,(18,sh-28))
        pygame.display.flip()

    def head_hit(self,pos):
        sw,sh=self.screen.get_size(); x,y=pos
        return sw*.22<x<sw*.78 and sh*.06<y<sh*.60

    def run(self):
        while self.alive:
            dt=min(self.clock.tick(FPS)/1000,.05)
            for e in pygame.event.get():
                if e.type==pygame.QUIT: self.alive=False
                elif e.type==pygame.MOUSEMOTION:
                    self.mouse.update(e.pos)
                    if self.pet: self.burst(*e.pos)
                elif e.type==pygame.MOUSEBUTTONDOWN and e.button==1:
                    self.mouse.update(e.pos)
                    if self.head_hit(e.pos):
                        self.pet=True; self.pet_started=self.now(); self.last_heart=self.now(); self.react("blush",1.2)
                    else:
                        self.react("surprised",.8); self.burst(*e.pos,2)
                elif e.type==pygame.MOUSEBUTTONUP and e.button==1 and self.pet:
                    self.pet=False; self.react("love" if self.now()-self.pet_started>.25 else "blush",1.5)
                    self.burst(self.screen.get_width()//2,self.screen.get_height()//2,4)
                elif e.type==pygame.KEYDOWN and e.key==pygame.K_ESCAPE: self.alive=False
            self.update(dt); self.draw()
        pygame.quit()

if __name__=="__main__": App().run()
