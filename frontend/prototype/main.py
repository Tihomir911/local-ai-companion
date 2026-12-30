#!/usr/bin/env python3
"""Layered Ludo character prototype. Runs locally; no network or AI backend."""
from __future__ import annotations

import io
import json
import math
import random
import time
import zipfile
from pathlib import Path

import pygame

W, H, FPS = 760, 820, 60
ROOT = Path(__file__).resolve().parent
ASSET_ARCHIVE = ROOT / "assets" / "ludo_layers.zip"
BG = (31, 29, 39)
TEXT = (218, 211, 226)
MUTED = (155, 148, 171)
PINK = (242, 150, 184)


def walk_layer_records(data):
    """Accept the common list/dict layouts used by layer-export manifests."""
    if isinstance(data, list):
        for item in data:
            if isinstance(item, dict):
                yield item
    elif isinstance(data, dict):
        for key in ("layers", "items", "objects", "children"):
            value = data.get(key)
            if isinstance(value, list):
                yield from walk_layer_records(value)
                return
        for value in data.values():
            if isinstance(value, dict) and any(k in value for k in ("file", "filename", "name")):
                yield value


def load_character():
    if not ASSET_ARCHIVE.exists():
        raise FileNotFoundError(
            f"Character archive not found: {ASSET_ARCHIVE}\n"
            "Expected frontend/prototype/assets/ludo_layers.zip"
        )

    with zipfile.ZipFile(ASSET_ARCHIVE) as archive:
        names = archive.namelist()
        manifest_name = next((n for n in names if n.lower().endswith("layers.json")), None)
        if not manifest_name:
            raise RuntimeError("layers.json is missing from the character archive")
        manifest = json.loads(archive.read(manifest_name).decode("utf-8-sig"))
        records = list(walk_layer_records(manifest))

        png_names = [n for n in names if n.lower().endswith(".png")]
        order = {}
        for record in records:
            filename = record.get("file") or record.get("filename") or record.get("name")
            if not filename:
                continue
            filename = str(filename).replace("\\", "/")
            match = next((n for n in png_names if n == filename or n.endswith("/" + filename)), None)
            if match:
                z = record.get("z_index", record.get("zIndex", record.get("index", 0)))
                try:
                    order[match] = float(z)
                except (TypeError, ValueError):
                    order[match] = 0.0

        # The export manifest uses z_index. If a variant omits it, retain archive order.
        if order:
            png_names = [n for n in png_names if n in order]
            png_names.sort(key=lambda n: order[n], reverse=True)
        else:
            png_names.sort()

        layers = []
        canvas_size = None
        for name in png_names:
            if "background" in Path(name).stem.lower():
                continue
            raw = archive.read(name)
            image = pygame.image.load(io.BytesIO(raw), name).convert_alpha()
            if canvas_size is None:
                canvas_size = image.get_size()
            if image.get_size() != canvas_size:
                raise RuntimeError(f"Layer canvas mismatch in {name}: {image.get_size()} != {canvas_size}")
            if image.get_bounding_rect().size != (0, 0):
                layers.append((Path(name).stem.lower(), image))

        if not layers:
            raise RuntimeError("No character PNG layers were loaded")
        composed = pygame.Surface(canvas_size, pygame.SRCALPHA, 32)
        for _, layer in layers:
            composed.blit(layer, (0, 0))
        return composed, layers


class App:
    def __init__(self):
        pygame.init()
        pygame.display.set_caption("LOCAL AI COMPANION — layered character")
        self.screen = pygame.display.set_mode((W, H), pygame.RESIZABLE)
        self.clock = pygame.time.Clock()
        self.font = pygame.font.Font(None, 22)
        self.small = pygame.font.Font(None, 18)
        self.started = time.monotonic()
        self.character, self.layers = load_character()
        self.character_rect = self.character.get_bounding_rect()
        self.character = self.character.subsurface(self.character_rect).copy()
        self.pet = False
        self.pet_started = 0.0
        self.expression = "neutral"
        self.expression_until = 0.0
        self.hearts = []
        self.last_heart = 0.0
        self.mouse = pygame.Vector2(W / 2, H / 2)
        self.alive = True

    def now(self):
        return time.monotonic() - self.started

    def react(self, state, duration=1.5):
        self.expression = state
        self.expression_until = self.now() + duration

    def burst(self, x, y, count=1):
        for _ in range(count):
            self.hearts.append([x + random.uniform(-18, 18), y,
                                random.uniform(-30, 30), random.uniform(-100, -55), 1.0])

    def draw_heart(self, surface, x, y, scale):
        r = max(3, int(7 * scale))
        points = [(x, y+r), (x-r*1.5, y-r*.2), (x-r*1.35, y-r*1.2),
                  (x-r*.5, y-r*1.25), (x, y-r*.5), (x+r*.5, y-r*1.25),
                  (x+r*1.35, y-r*1.2), (x+r*1.5, y-r*.2)]
        pygame.draw.polygon(surface, PINK, points)

    def update(self, dt):
        t = self.now()
        if self.pet:
            if t - self.last_heart > .22:
                self.burst(*self.mouse, count=1)
                self.last_heart = t
            if t - self.pet_started > .65:
                self.expression = "love"
        elif t > self.expression_until:
            self.expression = "neutral"
        for heart in self.hearts:
            heart[0] += heart[2] * dt
            heart[1] += heart[3] * dt
            heart[3] -= 8 * dt
            heart[4] -= .75 * dt
        self.hearts = [h for h in self.hearts if h[4] > 0]

    def draw(self):
        t = self.now()
        self.screen.fill(BG)
        sw, sh = self.screen.get_size()
        # Fit the original full-resolution illustration inside the window.
        max_w, max_h = sw * .82, sh * .84
        scale = min(max_w / self.character.get_width(), max_h / self.character.get_height())
        size = (max(1, round(self.character.get_width() * scale)),
                max(1, round(self.character.get_height() * scale)))
        sprite = pygame.transform.smoothscale(self.character, size)
        # Gentle idle motion; petting adds a tiny happy sway.
        angle = math.sin(t * 1.05) * 1.0
        if self.pet:
            angle += math.sin(t * 8.0) * 1.3
        sprite = pygame.transform.rotate(sprite, angle)
        bob = math.sin(t * 1.7) * 3.0
        rect = sprite.get_rect(center=(sw // 2, int(sh * .51 + bob)))
        self.screen.blit(sprite, rect)

        # Floating reactions are drawn in screen coordinates.
        for x, y, vx, vy, life in self.hearts:
            self.draw_heart(self.screen, int(x), int(y), max(.25, life))

        title = self.small.render("LOCAL AI COMPANION", True, TEXT)
        hint = self.small.render("click the head  •  hold + move to pet  •  Esc to close", True, MUTED)
        status_text = "purr... ♥" if self.pet else ("♡♡♡" if self.expression == "love" else "idle")
        status = self.small.render(status_text, True, (225, 195, 220))
        self.screen.blit(title, (18, 16))
        self.screen.blit(hint, (18, 39))
        self.screen.blit(status, (18, sh - 28))
        pygame.display.flip()

    def map_mouse(self, pos):
        sw, sh = self.screen.get_size()
        return pygame.Vector2(pos[0] * W / max(1, sw), pos[1] * H / max(1, sh))

    def head_hit(self, pos):
        # The exported portrait is upper-body; this generous normalized region
        # keeps interaction stable if the window is resized.
        sw, sh = self.screen.get_size()
        x, y = pos
        return sw * .22 < x < sw * .78 and sh * .08 < y < sh * .58

    def run(self):
        while self.alive:
            dt = min(self.clock.tick(FPS) / 1000, .05)
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.alive = False
                elif event.type == pygame.MOUSEMOTION:
                    self.mouse.update(event.pos)
                    if self.pet:
                        self.burst(*event.pos)
                elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    self.mouse.update(event.pos)
                    if self.head_hit(event.pos):
                        self.pet = True
                        self.pet_started = self.now()
                        self.last_heart = self.now()
                        self.react("blush", 1.2)
                    else:
                        self.react("surprised", .8)
                        self.burst(*event.pos, count=2)
                elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:
                    if self.pet:
                        self.pet = False
                        self.react("love" if self.now() - self.pet_started > .25 else "blush", 1.5)
                        self.burst(self.screen.get_width() // 2, self.screen.get_height() // 2, 4)
                elif event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                    self.alive = False
            self.update(dt)
            self.draw()
        pygame.quit()


if __name__ == "__main__":
    App().run()
