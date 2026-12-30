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
        # A softer, more character-like silhouette. Keep all geometry in the
        # 560x680 logical canvas so the existing mouse and petting logic stays intact.
        cx = 280 + math.sin(t * .72) * 2.4
        cy = 286 + math.sin(t * 1.55) * 1.7
        turn = math.sin(t * .53) * 2.0
        if self.pet:
            turn += math.sin(t * 8) * 1.1

        delta = self.mouse - pygame.Vector2(cx, cy)
        gx = max(-7, min(7, delta.x / W * 21))
        gy = max(-4, min(4, delta.y / H * 15))
        eye_open = .12 if t < self.blink_until else 1.0

        # Torso: rounded shoulders, a soft oversized striped sweater.
        self.ellipse((29, 27, 37), (91, 563, 378, 145))
        self.ellipse((30, 28, 38), (78, 478, 404, 260))
        self.ellipse((53, 49, 65), (91, 486, 378, 224))
        self.polygon(cubic((92, 520), (135, 480), (190, 472), (280, 478)) +
                     cubic((280, 478), (370, 472), (425, 480), (468, 520)) +
                     [(468, 680), (92, 680)], (35, 32, 43))
        # Fine fabric bands, slightly inset from the silhouette.
        # Four broad knit bands leave a clean lower margin in the window.
        for i in range(4):
            yy = 535 + i * 35
            pygame.draw.rect(self.canvas, (103, 99, 119) if i % 2 == 0 else (59, 55, 71),
                             (94, yy, 372, 23), border_radius=7)
            self.line((119, 115, 135), [(104, yy+3), (456, yy+3)], 1)
        # Soft shoulder seams and small fabric folds.
        self.line((145, 137, 158), [(105, 524), (143, 505), (181, 500)], 2)
        self.line((145, 137, 158), [(455, 524), (417, 505), (379, 500)], 2)
        self.line((76, 72, 89), [(190, 545), (181, 562)], 2)
        self.line((76, 72, 89), [(370, 545), (379, 562)], 2)

        # Neck: a tapered anatomical shape with side planes, tendons and clavicle.
        neck = (cubic((244, 405), (241, 430), (239, 470), (251, 491)) +
                cubic((251, 491), (263, 504), (297, 504), (309, 491)) +
                cubic((309, 491), (321, 470), (319, 430), (316, 405)))
        self.polygon(neck, (211, 165, 177), (137, 103, 119), 2)
        self.polygon(cubic((250, 414), (249, 443), (250, 474), (262, 491)) +
                     cubic((262, 491), (273, 498), (289, 498), (298, 491)) +
                     cubic((298, 491), (310, 473), (310, 443), (310, 414)), SKIN)
        self.polygon(cubic((252, 416), (255, 438), (263, 456), (270, 465)) +
                     cubic((270, 465), (263, 477), (260, 485), (263, 491)) +
                     cubic((263, 491), (250, 477), (249, 446), (252, 416)),
                     (235, 193, 197))
        self.line((192, 139, 154), [(253, 427), (257, 448), (267, 466)], 2)
        self.line((192, 139, 154), [(307, 427), (303, 448), (293, 466)], 2)
        self.line((255, 235, 232), [(261, 480), (273, 486), (287, 486), (299, 480)], 2)
        # Choker follows the neck in a curved, wrapped band, not a flat oval.
        choker_top = cubic((225, 466), (248, 451), (312, 451), (335, 466), 22)
        choker_outer = choker_top + cubic((335, 466), (329, 485), (315, 493), (280, 494), 18) + cubic((280, 494), (245, 493), (231, 485), (225, 466), 18)
        self.polygon(choker_outer, (25, 23, 33), (13, 12, 19), 2)
        self.line((104, 98, 117), cubic((232, 469), (254, 459), (306, 459), (328, 469), 20), 2)
        self.line((71, 66, 83), cubic((234, 477), (258, 488), (302, 488), (326, 477), 20), 2)
        self.line((174, 164, 185), [(243, 474), (255, 479), (269, 481)], 1)
        self.line((174, 164, 185), [(317, 474), (305, 479), (291, 481)], 1)
        # Small layered metal clasp and hanging charm.
        self.ellipse((18, 17, 26), (267, 468, 26, 22))
        self.ellipse((153, 145, 169), (270, 469, 20, 17))
        self.ellipse((224, 218, 235), (274, 470, 12, 10))
        self.ellipse((255, 247, 252), (277, 471, 5, 4))
        self.line((166, 157, 181), [(280, 486), (280, 493)], 2)
        self.ellipse((81, 74, 94), (274, 490, 12, 12))
        self.ellipse((224, 181, 207), (276, 492, 8, 8))

        # Back hair creates a soft frame around the face.
        self.ellipse((83, 79, 99), (128+turn, 105, 304, 342))
        self.ellipse(HAIR_DARK, (139+turn, 101, 282, 325))
        # Cat ears, with rounded inner pink shapes.
        self.polygon([(163+turn, 190), (137+turn, 79), (235+turn, 142),
                      (237+turn, 224)], (91, 86, 105), INK, 3)
        self.polygon([(397+turn, 190), (423+turn, 79), (325+turn, 142),
                      (323+turn, 224)], (91, 86, 105), INK, 3)
        self.polygon([(169+turn, 177), (151+turn, 101), (219+turn, 151),
                      (224+turn, 204)], HAIR, HAIR_DARK, 2)
        self.polygon([(391+turn, 177), (409+turn, 101), (341+turn, 151),
                      (336+turn, 204)], HAIR, HAIR_DARK, 2)
        self.polygon([(174+turn, 166), (160+turn, 115), (209+turn, 151)],
                     (224, 160, 181))
        self.polygon([(386+turn, 166), (400+turn, 115), (351+turn, 151)],
                     (224, 160, 181))
        self.line((247, 185, 202), [(173+turn, 157), (184+turn, 151)], 2)
        self.line((247, 185, 202), [(387+turn, 157), (376+turn, 151)], 2)

        # Face: gentle cheeks and a tapered chin, with warm shadow at the edge.
        face = (cubic((169+turn, 216), (171+turn, 164), (216+turn, 137), (280+turn, 137)) +
                cubic((280+turn, 137), (344+turn, 137), (389+turn, 164), (391+turn, 216)) +
                cubic((391+turn, 216), (399+turn, 318), (372+turn, 399), (280+turn, 431)) +
                cubic((280+turn, 431), (188+turn, 399), (161+turn, 318), (169+turn, 216)))
        self.polygon(face, (224, 184, 191), (105, 78, 91), 2)
        inner = (cubic((174+turn, 216), (177+turn, 170), (219+turn, 147), (280+turn, 147)) +
                 cubic((280+turn, 147), (341+turn, 147), (383+turn, 170), (386+turn, 216)) +
                 cubic((386+turn, 216), (392+turn, 313), (365+turn, 390), (280+turn, 420)) +
                 cubic((280+turn, 420), (195+turn, 390), (168+turn, 313), (174+turn, 216)))
        self.polygon(inner, SKIN)
        # Gentle face lighting and ears.
        self.ellipse((255, 234, 232), (202+turn, 205, 156, 122))
        self.polygon([(174+turn, 285), (153+turn, 277), (158+turn, 326),
                      (181+turn, 345)], SKIN_SHADE)
        self.polygon([(386+turn, 285), (407+turn, 277), (402+turn, 326),
                      (379+turn, 345)], SKIN_SHADE)

        # Eyes are intentionally larger and fully visible below the fringe.
        for side in (-1, 1):
            ex = (224 if side < 0 else 336) + turn + gx
            ey = 286 + gy
            if eye_open > .3:
                # Sculpted almond-shaped eye socket and tapered sclera.
                socket = (cubic((ex-35, ey+1), (ex-32, ey-26), (ex-12, ey-34), (ex+8, ey-30), 12) +
                          cubic((ex+8, ey-30), (ex+27, ey-27), (ex+36, ey-13), (ex+34, ey+4), 12) +
                          cubic((ex+34, ey+4), (ex+15, ey+22), (ex-14, ey+23), (ex-35, ey+1), 12))
                self.polygon(socket, (218, 185, 204), (112, 82, 116), 2)
                white_shape = (cubic((ex-31, ey), (ex-25, ey-22), (ex-8, ey-27), (ex+8, ey-24), 12) +
                               cubic((ex+8, ey-24), (ex+26, ey-21), (ex+31, ey-8), (ex+29, ey+3), 12) +
                               cubic((ex+29, ey+3), (ex+10, ey+18), (ex-14, ey+17), (ex-31, ey), 12))
                self.polygon(white_shape, (255, 248, 250))
                # Iris is a layered, slightly tapered oval with a dark limbal rim.
                iris = (cubic((ex-18, ey+2), (ex-20, ey-18), (ex-9, ey-26), (ex+2, ey-25), 12) +
                        cubic((ex+2, ey-25), (ex+19, ey-22), (ex+21, ey-3), (ex+15, ey+12), 12) +
                        cubic((ex+15, ey+12), (ex+7, ey+22), (ex-8, ey+20), (ex-18, ey+2), 12))
                self.polygon(iris, (69, 59, 105), (42, 37, 69), 2)
                self.ellipse((151, 139, 196), (ex-15, ey-18, 30, 36))
                self.ellipse((193, 177, 220), (ex-12, ey-5, 24, 22))
                self.ellipse((91, 79, 143), (ex-11, ey-12, 22, 30))
                self.ellipse((31, 28, 48), (ex-7, ey-12, 14, 29))
                # Radial iris facets and lower reflective crescent.
                for k in range(5):
                    xx = ex - 10 + k * 5
                    self.line((190, 173, 220), [(xx, ey+1), (xx+1, ey+9)], 1)
                self.line((225, 209, 239), [(ex-11, ey+13), (ex, ey+17), (ex+10, ey+12)], 2)
                self.ellipse((255, 255, 255), (ex-11, ey-16, 12, 13))
                self.ellipse((255, 226, 242), (ex+7, ey+3, 7, 8))
                self.ellipse((255, 255, 255), (ex+8, ey-9, 4, 5))
                self.ellipse((255, 247, 251), (ex-4, ey+13, 3, 3))
                # Layered upper lashes, outer wing and lower lash accents.
                self.line((48, 40, 58), [(ex-34, ey-2), (ex-27, ey-19),
                                         (ex-12, ey-29), (ex+8, ey-31),
                                         (ex+26, ey-22), (ex+35, ey-7)], 4)
                self.line((91, 70, 101), [(ex+21, ey-19), (ex+34, ey-29),
                                           (ex+37, ey-13)], 2)
                self.line((125, 99, 133), [(ex-27, ey+8), (ex-18, ey+17),
                                           (ex-7, ey+20)], 1)
                for k in range(3):
                    self.line((57, 48, 65), [(ex+side*22, ey-17-k),
                                              (ex+side*(28+k*3), ey-23-k*2)], 2)
            else:
                self.line((74, 61, 83), [(ex-28, ey), (ex-14, ey+7),
                                         (ex, ey+8), (ex+14, ey+7), (ex+28, ey)], 3)
            # soft arched brows
            brow_y = ey - (43 if eye_open > .3 else 27)
            self.line((105, 83, 112), [(ex-24, brow_y+3), (ex-11, brow_y-4),
                                       (ex+7, brow_y-5), (ex+23, brow_y+1)], 3)

        # Tiny nose, mouth and cheek blush.
        # Tiny button nose with a soft highlight rather than a hard dot.
        self.ellipse((225, 163, 174), (274+turn, 327+gy, 12, 7))
        self.ellipse((255, 204, 207), (268+turn, 329+gy, 8, 4))
        self.ellipse((255, 239, 239), (274+turn, 326+gy, 5, 3))
        if self.expression in ("happy", "love"):
            self.line((132, 75, 91), [(266+turn, 359), (274+turn, 367),
                                      (280+turn, 369), (286+turn, 367),
                                      (294+turn, 359)], 3)
        elif self.expression == "surprised":
            self.ellipse((132, 76, 91), (274+turn, 354, 13, 19))
            self.ellipse((244, 157, 170), (277+turn, 356, 7, 8))
        elif self.expression == "annoyed":
            self.line((132, 75, 91), [(267+turn, 364), (280+turn, 360),
                                      (293+turn, 364)], 3)
        else:
            self.line((132, 75, 91), [(267+turn, 361), (274+turn, 365),
                                      (280+turn, 366), (286+turn, 365),
                                      (293+turn, 361)], 2)

        # Soft blush is always faintly present; stronger while being petted.
        blush_alpha = 0.72 if self.expression in ("blush", "happy", "love") or self.pet else 0.34
        cheek = (239, 151, 177) if blush_alpha > .5 else (247, 187, 198)
        self.ellipse(cheek, (185+turn, 330, 42, 17))
        self.ellipse(cheek, (333+turn, 330, 42, 17))
        for side in (-1, 1):
            for k in range(3):
                self.line((224, 143, 165), [(280+side*(79+k*8)+turn, 335),
                                             (280+side*(84+k*8)+turn, 340)], 1)

        # Voluminous crown: overlapping curved masses create a fluffy silhouette.
        self.ellipse((75, 70, 91), (126+turn, 91, 308, 220))
        self.ellipse(HAIR_DARK, (137+turn, 83, 286, 204))
        self.ellipse((158, 155, 176), (143+turn, 88, 270, 177))
        self.ellipse(HAIR, (146+turn, 83, 268, 179))
        # Layered crown tufts break the simple circular cap into soft locks.
        crown_tufts = [
            (cubic((154+turn, 173), (139+turn, 135), (155+turn, 91), (198+turn, 91)) +
             cubic((198+turn, 91), (218+turn, 91), (232+turn, 111), (239+turn, 143)) +
             [(220+turn, 183), (185+turn, 174)], (183, 180, 199)),
            (cubic((208+turn, 143), (206+turn, 99), (239+turn, 72), (277+turn, 88)) +
             cubic((277+turn, 88), (304+turn, 99), (311+turn, 127), (303+turn, 164)) +
             [(278+turn, 191), (250+turn, 170)], HAIR_LIGHT),
            (cubic((278+turn, 143), (294+turn, 100), (328+turn, 91), (359+turn, 116)) +
             cubic((359+turn, 116), (383+turn, 138), (377+turn, 174), (354+turn, 195)) +
             [(328+turn, 190), (307+turn, 165)], (184, 180, 199)),
        ]
        for tuft, shade in crown_tufts:
            self.polygon(tuft, shade, HAIR_DARK, 2)
        # Side locks frame, but do not cover the eyes or cheeks.
        left_lock = (cubic((174+turn, 183), (139+turn, 231), (151+turn, 301), (185+turn, 342)) +
                     cubic((185+turn, 342), (180+turn, 295), (197+turn, 253), (216+turn, 222)))
        self.polygon(left_lock, HAIR, HAIR_DARK, 2)
        right_lock = (cubic((386+turn, 183), (421+turn, 231), (409+turn, 301), (375+turn, 342)) +
                      cubic((375+turn, 342), (380+turn, 295), (363+turn, 253), (344+turn, 222)))
        self.polygon(right_lock, HAIR, HAIR_DARK, 2)

        # Fringe: several curved tufts with open space above the eyes.
        fringe = [
            (cubic((153+turn, 190), (151+turn, 143), (177+turn, 113), (211+turn, 111)) +
             cubic((211+turn, 111), (229+turn, 112), (242+turn, 139), (246+turn, 177)) +
             [(232+turn, 216), (211+turn, 197), (192+turn, 182)], HAIR),
            (cubic((202+turn, 154), (211+turn, 112), (244+turn, 91), (274+turn, 101)) +
             cubic((274+turn, 101), (294+turn, 110), (302+turn, 143), (300+turn, 181)) +
             [(282+turn, 213), (267+turn, 187), (247+turn, 176)], HAIR_LIGHT),
            (cubic((271+turn, 151), (289+turn, 111), (321+turn, 103), (346+turn, 121)) +
             cubic((346+turn, 121), (365+turn, 139), (366+turn, 171), (353+turn, 205)) +
             [(331+turn, 218), (316+turn, 185), (300+turn, 177)], HAIR),
            (cubic((333+turn, 170), (354+turn, 132), (383+turn, 131), (402+turn, 157)) +
             cubic((402+turn, 157), (414+turn, 188), (398+turn, 220), (375+turn, 239)) +
             [(360+turn, 210), (348+turn, 190)], HAIR_SHADOW),
        ]
        for points, color in fringe:
            self.polygon(points, color, HAIR_DARK, 2)

        # Many tapered strand strokes add direction, shine and depth.
        self.line((226, 222, 237), [(154+turn, 164), (165+turn, 137),
                                    (188+turn, 116), (211+turn, 111)], 3)
        self.line((231, 226, 239), [(244+turn, 139), (257+turn, 119),
                                    (276+turn, 114), (291+turn, 121)], 3)
        self.line((224, 218, 234), [(305+turn, 132), (324+turn, 122),
                                    (343+turn, 135), (352+turn, 151)], 3)
        self.line((119, 115, 137), [(165+turn, 184), (177+turn, 161),
                                    (194+turn, 149)], 2)
        self.line((119, 115, 137), [(222+turn, 169), (236+turn, 151),
                                    (253+turn, 143)], 2)
        self.line((119, 115, 137), [(294+turn, 164), (312+turn, 147),
                                    (331+turn, 145)], 2)
        self.line((119, 115, 137), [(350+turn, 181), (368+turn, 166),
                                    (380+turn, 168)], 2)
        # Soft shadow seams between locks.
        self.line((112, 107, 129), [(199+turn, 181), (215+turn, 198),
                                    (230+turn, 215)], 2)
        self.line((112, 107, 129), [(302+turn, 181), (319+turn, 198),
                                    (333+turn, 214)], 2)
        self.line((234, 229, 242), [(213+turn, 161), (226+turn, 145),
                                    (239+turn, 142)], 2)
        self.line((234, 229, 242), [(319+turn, 155), (337+turn, 151),
                                    (349+turn, 164)], 2)
        self.line((145, 141, 164), [(160+turn, 213), (154+turn, 254),
                                    (166+turn, 291)], 2)
        self.line((145, 141, 164), [(400+turn, 213), (406+turn, 254),
                                    (394+turn, 291)], 2)
        # Small star-shaped hair pin, replacing the harsh X mark.
        pin = (365+round(turn), 184)
        for angle in (0, math.pi/2, math.pi, 3*math.pi/2):
            ex = pin[0] + math.cos(angle) * 8
            ey = pin[1] + math.sin(angle) * 8
            self.line((246, 205, 222), [pin, (ex, ey)], 3)
        self.ellipse((255, 233, 244), (pin[0]-3, pin[1]-3, 6, 6))
        self.ellipse((240, 235, 246), (201+turn, 105, 25, 7))
        self.ellipse((240, 235, 246), (291+turn, 99, 20, 6))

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
