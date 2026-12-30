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

        # Sweater silhouette: shoulders, upper arms, sleeves and torso are
        # separate tailored shapes instead of a single oval with rectangles.
        self.polygon(cubic((280, 486), (226, 472), (174, 478), (132, 500)) +
                     cubic((132, 500), (103, 513), (88, 541), (84, 579)) +
                     cubic((84, 579), (79, 614), (83, 653), (91, 680)) +
                     [(469, 680)] +
                     cubic((469, 680), (477, 653), (481, 614), (476, 579)) +
                     cubic((476, 579), (472, 541), (457, 513), (428, 500)) +
                     cubic((428, 500), (386, 478), (334, 472), (280, 486)),
                     (31, 29, 40), (17, 16, 24), 3)
        # Left and right sleeve caps, with curved outer seams.
        self.polygon(cubic((128, 501), (104, 511), (91, 536), (89, 571)) +
                     cubic((89, 571), (111, 578), (133, 572), (151, 554)) +
                     cubic((151, 554), (158, 532), (153, 514), (128, 501)),
                     (47, 43, 58), (22, 20, 30), 2)
        self.polygon(cubic((432, 501), (456, 511), (469, 536), (471, 571)) +
                     cubic((471, 571), (449, 578), (427, 572), (409, 554)) +
                     cubic((409, 554), (402, 532), (407, 514), (432, 501)),
                     (47, 43, 58), (22, 20, 30), 2)
        # Shoulder yoke and chest panel have their own curved seam lines.
        self.polygon(cubic((132, 503), (176, 478), (220, 482), (280, 492)) +
                     cubic((280, 492), (340, 482), (384, 478), (428, 503)) +
                     cubic((428, 503), (392, 529), (342, 536), (280, 532)) +
                     cubic((280, 532), (218, 536), (168, 529), (132, 503)),
                     (42, 39, 53), (87, 80, 99), 2)
        self.line((139, 132, 153), [(143, 508), (178, 495), (214, 496)], 2)
        self.line((139, 132, 153), [(417, 508), (382, 495), (346, 496)], 2)
        self.line((76, 72, 89), [(111, 540), (127, 550), (145, 551)], 2)
        self.line((76, 72, 89), [(449, 540), (433, 550), (415, 551)], 2)
        # Knit stripes follow the chest curvature and taper toward the sides.
        stripe_colors = [(111, 106, 126), (59, 55, 72), (112, 107, 127),
                         (59, 55, 72), (112, 107, 127)]
        for i, yy in enumerate((548, 583, 618, 653, 688)):
            band = (cubic((96, yy), (169, yy-5), (215, yy-2), (280, yy+1), 20) +
                    cubic((280, yy+1), (345, yy-2), (391, yy-5), (464, yy), 20) +
                    cubic((464, yy), (450, yy+17), (410, yy+18), (280, yy+17), 20) +
                    cubic((280, yy+17), (150, yy+18), (110, yy+17), (96, yy), 20))
            self.polygon(band, stripe_colors[i], None)
            self.line((143, 137, 158), [(112, yy+3), (170, yy+1), (224, yy+3)], 1)
            self.line((143, 137, 158), [(448, yy+3), (390, yy+1), (336, yy+3)], 1)
        # Sleeve folds and soft fabric tension around the armpits.
        for pts in ([(111, 562), (126, 570), (143, 572)],
                    [(117, 580), (135, 585), (149, 583)],
                    [(449, 562), (434, 570), (417, 572)],
                    [(443, 580), (425, 585), (411, 583)]):
            self.line((83, 77, 96), pts, 2)
        self.line((24, 22, 32), [(177, 535), (169, 551), (172, 567)], 2)
        self.line((24, 22, 32), [(383, 535), (391, 551), (388, 567)], 2)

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

        # Rear hair is a deliberate scalloped silhouette, not a circle:
        # layered locks fan around the head and taper into the nape.
        back_hair = (cubic((169+turn, 212), (127+turn, 170), (132+turn, 111), (181+turn, 91)) +
                     cubic((181+turn, 91), (215+turn, 66), (250+turn, 79), (280+turn, 83)) +
                     cubic((280+turn, 83), (318+turn, 72), (365+turn, 83), (392+turn, 112)) +
                     cubic((392+turn, 112), (432+turn, 145), (428+turn, 196), (391+turn, 226)) +
                     cubic((391+turn, 226), (418+turn, 278), (413+turn, 347), (377+turn, 402)) +
                     cubic((377+turn, 402), (350+turn, 433), (322+turn, 449), (309+turn, 455)) +
                     cubic((309+turn, 455), (280+turn, 468), (251+turn, 455), (251+turn, 455)) +
                     cubic((251+turn, 455), (210+turn, 433), (183+turn, 402), (157+turn, 365)) +
                     cubic((157+turn, 365), (132+turn, 316), (137+turn, 260), (169+turn, 212)))
        self.polygon(back_hair, (70, 67, 84), (39, 36, 51), 3)
        # Separate back locks with pointed ends and cool shadow planes.
        self.polygon(cubic((158+turn, 205), (133+turn, 268), (148+turn, 344), (190+turn, 390)) +
                     cubic((190+turn, 390), (176+turn, 336), (183+turn, 275), (210+turn, 232)),
                     (119, 115, 137), (72, 68, 87), 2)
        self.polygon(cubic((402+turn, 205), (427+turn, 268), (412+turn, 344), (370+turn, 390)) +
                     cubic((370+turn, 390), (384+turn, 336), (377+turn, 275), (350+turn, 232)),
                     (119, 115, 137), (72, 68, 87), 2)
        self.line((157, 151, 176), [(153+turn, 244), (149+turn, 290), (164+turn, 337)], 2)
        self.line((157, 151, 176), [(407+turn, 244), (411+turn, 290), (396+turn, 337)], 2)
        # Cat ears sit in front of the rear hair and have layered inner fur.
        left_ear = (cubic((161+turn, 206), (148+turn, 168), (140+turn, 111), (135+turn, 79)) +
                    cubic((135+turn, 79), (166+turn, 89), (205+turn, 113), (235+turn, 146)) +
                    cubic((235+turn, 146), (222+turn, 174), (198+turn, 199), (161+turn, 206)))
        right_ear = (cubic((399+turn, 206), (412+turn, 168), (420+turn, 111), (425+turn, 79)) +
                     cubic((425+turn, 79), (394+turn, 89), (355+turn, 113), (325+turn, 146)) +
                     cubic((325+turn, 146), (338+turn, 174), (362+turn, 199), (399+turn, 206)))
        self.polygon(left_ear, (73, 68, 87), (35, 32, 45), 3)
        self.polygon(right_ear, (73, 68, 87), (35, 32, 45), 3)
        self.polygon(cubic((158+turn, 177), (153+turn, 144), (147+turn, 112), (145+turn, 99)) +
                     cubic((145+turn, 99), (173+turn, 113), (197+turn, 132), (218+turn, 151)) +
                     cubic((218+turn, 151), (199+turn, 162), (180+turn, 174), (158+turn, 177)),
                     (174, 163, 183), (106, 98, 119), 2)
        self.polygon(cubic((402+turn, 177), (407+turn, 144), (413+turn, 112), (415+turn, 99)) +
                     cubic((415+turn, 99), (387+turn, 113), (363+turn, 132), (342+turn, 151)) +
                     cubic((342+turn, 151), (361+turn, 162), (380+turn, 174), (402+turn, 177)),
                     (174, 163, 183), (106, 98, 119), 2)
        self.polygon([(160+turn, 164), (151+turn, 116), (193+turn, 145),
                      (207+turn, 155), (176+turn, 168)], (226, 164, 190))
        self.polygon([(400+turn, 164), (409+turn, 116), (367+turn, 145),
                      (353+turn, 155), (384+turn, 168)], (226, 164, 190))
        self.line((255, 202, 219), [(150+turn, 119), (164+turn, 128), (181+turn, 140)], 2)
        self.line((255, 202, 219), [(410+turn, 119), (396+turn, 128), (379+turn, 140)], 2)
        self.line((120, 111, 139), [(158+turn, 179), (177+turn, 188), (195+turn, 185)], 2)
        self.line((120, 111, 139), [(402+turn, 179), (383+turn, 188), (365+turn, 185)], 2)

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

        # Small open triangular nose: two soft nostril wings and a broken bridge.
        self.line((202, 145, 158), [(277+turn, 324+gy), (272+turn, 332+gy),
                                    (280+turn, 335+gy), (288+turn, 331+gy)], 2)
        self.line((255, 239, 239), [(278+turn, 325+gy), (275+turn, 329+gy)], 1)
        self.line((185, 132, 149), [(270+turn, 334+gy), (273+turn, 336+gy)], 1)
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
            # Left outer sweep, broken into tapered overlapping locks.
            (cubic((151+turn, 190), (145+turn, 151), (162+turn, 119), (195+turn, 108)) +
             cubic((195+turn, 108), (209+turn, 105), (222+turn, 121), (229+turn, 151)) +
             [(216+turn, 179), (202+turn, 165), (190+turn, 155), (176+turn, 174)], (160, 156, 177)),
            (cubic((177+turn, 163), (181+turn, 129), (204+turn, 111), (226+turn, 116)) +
             cubic((226+turn, 116), (241+turn, 126), (245+turn, 151), (243+turn, 181)) +
             [(224+turn, 213), (207+turn, 190), (195+turn, 180)], HAIR_LIGHT),
            (cubic((205+turn, 153), (208+turn, 118), (229+turn, 94), (252+turn, 98)) +
             cubic((252+turn, 98), (268+turn, 105), (273+turn, 130), (268+turn, 159)) +
             [(249+turn, 190), (232+turn, 171), (220+turn, 163)], (192, 188, 207)),
            # Center locks form a broken, layered fringe with pointed ends.
            (cubic((238+turn, 145), (244+turn, 111), (263+turn, 94), (284+turn, 101)) +
             cubic((284+turn, 101), (300+turn, 110), (302+turn, 137), (294+turn, 166)) +
             [(276+turn, 196), (263+turn, 174), (251+turn, 162)], HAIR_LIGHT),
            (cubic((276+turn, 147), (286+turn, 112), (309+turn, 101), (329+turn, 115)) +
             cubic((329+turn, 115), (345+turn, 130), (343+turn, 157), (329+turn, 184)) +
             [(307+turn, 211), (297+turn, 184), (289+turn, 168)], (181, 177, 195)),
            (cubic((311+turn, 153), (323+turn, 121), (348+turn, 115), (367+turn, 133)) +
             cubic((367+turn, 133), (382+turn, 153), (373+turn, 184), (353+turn, 207)) +
             [(335+turn, 222), (328+turn, 190), (323+turn, 175)], HAIR),
            # Right outer side lock sweeps across the temple.
            (cubic((354+turn, 166), (370+turn, 140), (390+turn, 144), (404+turn, 165)) +
             cubic((404+turn, 165), (410+turn, 192), (393+turn, 220), (373+turn, 239)) +
             [(359+turn, 211), (351+turn, 188)], HAIR_SHADOW),
        ]
        for points, color in fringe:
            self.polygon(points, color, (79, 75, 96), 2)
        # Fine engraved strand seams between individual fringe locks.
        for strand in (
            [(162+turn, 159), (174+turn, 137), (190+turn, 124)],
            [(199+turn, 158), (209+turn, 135), (224+turn, 124)],
            [(236+turn, 151), (247+turn, 128), (260+turn, 116)],
            [(274+turn, 151), (286+turn, 128), (302+turn, 119)],
            [(311+turn, 159), (325+turn, 140), (341+turn, 136)],
            [(350+turn, 176), (365+turn, 157), (380+turn, 158)],
        ):
            self.line((224, 218, 234), strand, 2)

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
