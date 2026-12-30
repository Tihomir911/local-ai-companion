#!/usr/bin/env python3
"""Standalone vector-art character prototype. No backend/network required."""
import math
import random
import time

import pygame
import pygame.gfxdraw

W, H, FPS = 560, 680, 60
BG = (39, 38, 47)
PANEL = (49, 47, 59)
INK = (38, 34, 45)
HAIR_DARK = (91, 88, 108)
HAIR = (174, 171, 190)
HAIR_LIGHT = (211, 208, 222)
HAIR_SHADOW = (139, 135, 157)
SKIN = (247, 220, 220)
SKIN_SHADE = (225, 181, 190)
SKIN_LIGHT = (255, 239, 238)
EYE = (126, 125, 174)
EYE_DARK = (67, 63, 91)
PINK = (238, 139, 164)
STRIPE = (105, 101, 119)
WHITE = (255, 250, 252)


def cubic(a, b, c, d, steps=18):
    """Sample a cubic Bezier curve into a smooth polygon edge."""
    out = []
    for i in range(steps + 1):
        t = i / steps
        u = 1 - t
        out.append((u**3*a[0] + 3*u*u*t*b[0] + 3*u*t*t*c[0] + t**3*d[0],
                    u**3*a[1] + 3*u*u*t*b[1] + 3*u*t*t*c[1] + t**3*d[1]))
    return out


class App:
    def __init__(self):
        pygame.init()
        pygame.display.set_caption("LOCAL AI COMPANION — character prototype")
        self.screen = pygame.display.set_mode((W, H), pygame.RESIZABLE)
        self.canvas = pygame.Surface((W, H))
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

    def polygon(self, points, color, outline=None, width=2):
        pts = [(int(x), int(y)) for x, y in points]
        if len(pts) < 3:
            return
        pygame.gfxdraw.filled_polygon(self.canvas, pts, color)
        pygame.gfxdraw.aapolygon(self.canvas, pts, color)
        if outline:
            pygame.draw.aalines(self.canvas, outline, True, pts)
            if width > 1:
                pygame.draw.lines(self.canvas, outline, True, pts, width)

    def ellipse(self, color, rect, outline=None, width=1):
        r = pygame.Rect(round(rect[0]), round(rect[1]), round(rect[2]), round(rect[3]))
        pygame.gfxdraw.filled_ellipse(self.canvas, r.centerx, r.centery,
                                      max(1, r.width // 2), max(1, r.height // 2), color)
        pygame.gfxdraw.aaellipse(self.canvas, r.centerx, r.centery,
                                 max(1, r.width // 2), max(1, r.height // 2), color)
        if outline:
            pygame.draw.ellipse(self.canvas, outline, r, width)

    def line(self, color, points, width=2):
        pygame.draw.lines(self.canvas, color, False,
                          [(round(x), round(y)) for x, y in points], width)

    def heart(self, x, y, scale=1, color=PINK):
        r = max(3, int(7 * scale))
        pts = [(x, y+r), (x-r*1.6, y-r*.3), (x-r*1.45, y-r*1.25),
               (x-r*.55, y-r*1.3), (x, y-r*.55), (x+r*.55, y-r*1.3),
               (x+r*1.45, y-r*1.25), (x+r*1.6, y-r*.3)]
        self.polygon(pts, color)

    def burst(self, x, y, count=1):
        for _ in range(count):
            self.hearts.append([x + random.uniform(-16, 16), y,
                                random.uniform(-34, 34), random.uniform(-110, -55), 1.0])

    def react(self, name, duration=1.3):
        self.expression, self.expression_until = name, self.now() + duration

    def draw_character(self, t):
        cx = 280 + math.sin(t * .72) * 3.2
        cy = 286 + math.sin(t * 1.55) * 2.2
        turn = math.sin(t * .53) * 2.5
        if self.pet:
            turn += math.sin(t * 8) * 1.4

        delta = self.mouse - pygame.Vector2(cx, cy)
        gx = max(-7, min(7, delta.x / W * 22))
        gy = max(-4, min(4, delta.y / H * 16))
        eye_open = .12 if t < self.blink_until else 1.0

        # Soft silhouette shadow and shoulders.
        self.ellipse((30, 28, 38), (91, 565, 378, 145))
        self.ellipse(INK, (75, 445, 410, 315))
        self.ellipse((57, 53, 69), (91, 478, 378, 220))
        # Striped oversized top, with a rounded collar.
        for i in range(5):
            yy = 505 + i * 43
            pygame.draw.rect(self.canvas, STRIPE if i % 2 == 0 else (66, 62, 78),
                             (82, yy, 396, 27))
        self.ellipse((49, 45, 59), (190, 463, 180, 75))
        self.ellipse((24, 22, 30), (205, 456, 150, 48))
        self.ellipse((102, 96, 116), (214, 458, 132, 35))

        # Neck and a thin black choker with a small silver charm.
        pygame.draw.rect(self.canvas, SKIN_SHADE, (245, 420, 70, 87), border_radius=24)
        pygame.draw.rect(self.canvas, SKIN, (250, 414, 60, 83), border_radius=22)
        pygame.draw.rect(self.canvas, (31, 29, 38), (237, 467, 86, 17), border_radius=7)
        pygame.draw.rect(self.canvas, (164, 159, 178), (275, 470, 10, 12), border_radius=3)
        pygame.draw.circle(self.canvas, (224, 218, 231), (280, 476), 3)

        # Back hair, side volume and cat ears.
        self.ellipse(HAIR_DARK, (139 + turn, 110, 282, 325))
        self.polygon([(164+turn, 211), (125+turn, 78), (231+turn, 151),
                      (235+turn, 250)], INK, HAIR_DARK, 3)
        self.polygon([(396+turn, 211), (435+turn, 78), (329+turn, 151),
                      (325+turn, 250)], INK, HAIR_DARK, 3)
        self.polygon([(171+turn, 188), (143+turn, 93), (220+turn, 150),
                      (224+turn, 220)], HAIR, HAIR_DARK, 2)
        self.polygon([(389+turn, 188), (417+turn, 93), (340+turn, 150),
                      (336+turn, 220)], HAIR, HAIR_DARK, 2)
        self.polygon([(177+turn, 173), (154+turn, 111), (205+turn, 151)],
                     (207, 151, 174))
        self.polygon([(383+turn, 173), (406+turn, 111), (355+turn, 151)],
                     (207, 151, 174))

        # Face: tapered jaw instead of a circular placeholder.
        face = [(160+turn, 218), (177+turn, 169), (218+turn, 143),
                (280+turn, 137), (342+turn, 143), (383+turn, 169),
                (400+turn, 218), (391+turn, 331), (363+turn, 393),
                (325+turn, 426), (280+turn, 438), (235+turn, 426),
                (197+turn, 393), (169+turn, 331)]
        self.polygon(face, SKIN_SHADE, (90, 67, 79), 2)
        inner = [(164+turn, 218), (181+turn, 174), (220+turn, 150),
                 (280+turn, 145), (340+turn, 150), (379+turn, 174),
                 (396+turn, 218), (386+turn, 326), (359+turn, 386),
                 (322+turn, 418), (280+turn, 429), (238+turn, 418),
                 (201+turn, 386), (174+turn, 326)]
        self.polygon(inner, SKIN)
        self.ellipse((255, 230, 231), (206+turn, 188, 74, 28))
        self.ellipse((255, 230, 231), (280+turn, 188, 74, 28))

        # Ears.
        self.polygon([(163+turn, 285), (145+turn, 276), (150+turn, 326),
                      (174+turn, 344)], SKIN_SHADE)
        self.polygon([(397+turn, 285), (415+turn, 276), (410+turn, 326),
                      (386+turn, 344)], SKIN_SHADE)

        # Eyes with lavender irises, layered highlights and expressive brows.
        for side in (-1, 1):
            ex = 225 if side < 0 else 335
            ex += turn + gx
            ey = 286 + gy
            if eye_open > .3:
                self.ellipse((255, 248, 249), (ex-29, ey-19, 58, 42))
                self.ellipse(EYE_DARK, (ex-17, ey-17, 34, 39))
                self.ellipse(EYE, (ex-15, ey-16, 30, 35))
                self.ellipse((83, 81, 132), (ex-10, ey-10, 20, 26))
                self.ellipse((34, 31, 46), (ex-7, ey-8, 14, 26))
                self.ellipse(WHITE, (ex-10, ey-12, 9, 10))
                self.ellipse((232, 224, 245), (ex+5, ey+5, 6, 7))
                self.ellipse((239, 190, 205), (ex-25, ey+14, 11, 5))
                self.line(INK, [(ex-31, ey-12), (ex-19, ey-24), (ex-4, ey-27),
                                (ex+15, ey-23), (ex+29, ey-12)], 3)
                for k in range(3):
                    self.line(INK, [(ex+side*22, ey-15-k*2),
                                    (ex+side*(29+k*3), ey-22-k*2)], 2)
            else:
                self.line(EYE_DARK, [(ex-27, ey), (ex-14, ey+6),
                                     (ex, ey+8), (ex+14, ey+6), (ex+27, ey)], 3)
            brow_y = ey - (39 if eye_open > .3 else 24)
            self.line(HAIR_DARK, [(ex-25, brow_y+3), (ex-9, brow_y-3),
                                  (ex+10, brow_y-2), (ex+25, brow_y+4)], 3)

        # Nose, mouth and cheek tint.
        self.ellipse((222, 164, 174), (274+turn, 326+gy, 12, 7))
        if self.expression in ("happy", "love"):
            self.line((128, 77, 91), [(267+turn, 359), (280+turn, 368),
                                      (293+turn, 359)], 3)
        elif self.expression == "surprised":
            self.ellipse((132, 76, 91), (274+turn, 354, 13, 20))
        elif self.expression == "annoyed":
            self.line((128, 77, 91), [(267+turn, 363), (280+turn, 359),
                                      (293+turn, 363)], 3)
        else:
            self.line((128, 77, 91), [(269+turn, 362), (280+turn, 365),
                                      (291+turn, 362)], 2)

        if self.expression in ("blush", "happy", "love") or self.pet:
            for side in (-1, 1):
                self.ellipse((239, 151, 171), (280+side*83+turn, 337, 31, 13))
                for k in range(3):
                    self.line((215, 125, 151),
                              [(280+side*(78+k*8)+turn, 339),
                               (280+side*(83+k*8)+turn, 345)], 1)

        # Fluffy silver hair cap and deliberately separated locks.
        self.ellipse(HAIR_DARK, (143+turn, 104, 274, 176))
        self.ellipse(HAIR, (149+turn, 91, 262, 174))
        # Side locks frame the cheeks.
        left_lock = cubic((177+turn, 175), (133+turn, 230), (160+turn, 337),
                          (198+turn, 375)) + cubic((198+turn, 375), (176+turn, 307),
                          (208+turn, 258), (225+turn, 220))
        self.polygon(left_lock, HAIR, HAIR_DARK, 2)
        right_lock = cubic((383+turn, 175), (427+turn, 230), (400+turn, 337),
                           (362+turn, 375)) + cubic((362+turn, 375), (384+turn, 307),
                           (352+turn, 258), (335+turn, 220))
        self.polygon(right_lock, HAIR, HAIR_DARK, 2)
        # Layered bangs: asymmetrical, soft pointed tufts.
        bangs = [
            ([(157,181),(164,119),(208,108),(245,154),(235,224),(205,247),(197,194)], HAIR),
            ([(190,157),(211,99),(263,99),(285,154),(274,230),(250,248),(244,181)], HAIR_LIGHT),
            ([(245,145),(282,91),(328,105),(343,161),(326,225),(302,246),(291,179)], HAIR),
            ([(303,151),(350,108),(393,130),(401,191),(370,247),(348,224),(355,177)], HAIR_SHADOW),
        ]
        for points, color in bangs:
            pts = [(x+turn, y) for x, y in points]
            self.polygon(pts, color, HAIR_DARK, 2)
        # Fine strand highlights.
        self.line((224, 220, 232), [(184+turn, 157), (193+turn, 132),
                                   (216+turn, 119)], 3)
        self.line((226, 222, 236), [(250+turn, 139), (263+turn, 119),
                                   (278+turn, 111)], 3)
        self.line((157, 153, 177), [(318+turn, 132), (342+turn, 121),
                                   (365+turn, 139)], 2)
        self.line(HAIR_DARK, [(153+turn, 204), (144+turn, 264),
                              (162+turn, 315)], 3)
        self.line(HAIR_DARK, [(407+turn, 204), (416+turn, 264),
                              (398+turn, 315)], 3)

        # Tiny hair clip and soft shine accents.
        pygame.draw.line(self.canvas, (111, 106, 128),
                         (356+round(turn), 172), (372+round(turn), 188), 4)
        pygame.draw.line(self.canvas, (111, 106, 128),
                         (372+round(turn), 172), (356+round(turn), 188), 4)
        self.ellipse((235, 231, 242), (205+turn, 104, 28, 8))
        self.ellipse((235, 231, 242), (292+turn, 96, 20, 6))

    def update(self, dt):
        t = self.now()
        if t >= self.next_blink:
            self.blink_until = t + .13
            self.next_blink = t + random.uniform(2.0, 4.8)
        if self.pet:
            self.pet_time += dt
            if t - self.last_heart > .16:
                self.burst(self.mouse.x, self.mouse.y - 25)
                self.last_heart = t
            if self.pet_time > 1:
                self.react("love", 1.5)
        elif t > self.expression_until:
            self.expression = "neutral"
        for p in self.hearts:
            p[0] += p[2] * dt
            p[1] += p[3] * dt
            p[3] -= 10 * dt
            p[4] -= .8 * dt
        self.hearts = [p for p in self.hearts if p[4] > 0]

    def draw(self):
        self.canvas.fill(BG)
        self.ellipse(PANEL, (74, 80, 412, 515))
        pygame.draw.ellipse(self.canvas, (68, 64, 80), (74, 80, 412, 515), 2)
        self.draw_character(self.now())
        for x, y, vx, vy, life in self.hearts:
            self.heart(x, y, max(.25, life))
        self.canvas.blit(self.small.render("LOCAL AI COMPANION", True, (218, 211, 226)), (18, 16))
        self.canvas.blit(self.small.render("click the head  •  hold + move to pet",
                                           True, (160, 153, 175)), (18, 38))
        status = "purr... ♥" if self.pet else ("♡♡♡" if self.expression == "love" else "just chilling")
        self.canvas.blit(self.small.render(status, True, (215, 198, 222)), (18, H-30))
        sw, sh = self.screen.get_size()
        scaled = pygame.transform.smoothscale(self.canvas, (max(1, sw), max(1, sh)))
        self.screen.blit(scaled, (0, 0))
        pygame.display.flip()

    def to_canvas(self, pos):
        sw, sh = self.screen.get_size()
        return (pos[0] * W / max(1, sw), pos[1] * H / max(1, sh))

    def run(self):
        while self.alive:
            dt = min(self.clock.tick(FPS) / 1000, .05)
            for e in pygame.event.get():
                if e.type == pygame.QUIT:
                    self.alive = False
                elif e.type == pygame.MOUSEMOTION:
                    self.mouse.update(self.to_canvas(e.pos))
                    if self.pet:
                        self.burst(*self.mouse)
                elif e.type == pygame.MOUSEBUTTONDOWN and e.button == 1:
                    self.mouse.update(self.to_canvas(e.pos))
                    x, y = self.mouse
                    head = pygame.Rect(128, 105, 304, 330)
                    if head.collidepoint(x, y):
                        self.pet = True
                        self.pet_time = 0
                        self.last_heart = self.now()
                        self.react("blush", 1.5)
                    else:
                        self.react("surprised", .8)
                        self.burst(x, y, count=2)
                elif e.type == pygame.MOUSEBUTTONUP and e.button == 1:
                    if self.pet:
                        self.pet = False
                        self.react("love" if self.pet_time > .25 else "blush", 1.6)
                        self.burst(280, 286, count=4)
                elif e.type == pygame.KEYDOWN and e.key == pygame.K_ESCAPE:
                    self.alive = False
            self.update(dt)
            self.draw()
        pygame.quit()


if __name__ == "__main__":
    App().run()
