"""화면 흔들림, 파티클, 떠오르는 글자 같은 연출 효과."""
from __future__ import annotations

import math
import random

import pygame


class Shake:
    def __init__(self):
        self.time = 0.0
        self.power = 0.0

    def start(self, power=10.0, time=0.35):
        self.power, self.time = power, time

    def update(self, dt):
        self.time = max(0.0, self.time - dt)

    def offset(self):
        if self.time <= 0:
            return 0, 0
        p = self.power * min(1.0, self.time / 0.35)
        return random.uniform(-p, p), random.uniform(-p, p)


class Particles:
    def __init__(self):
        self.items = []  # [x, y, vx, vy, 수명, 최대 수명, 색, 크기]

    def burst(self, x, y, color, count=18, speed=220, size=4, gravity=True):
        for _ in range(count):
            ang = random.uniform(0, math.tau)
            spd = random.uniform(speed * 0.3, speed)
            life = random.uniform(0.35, 0.7)
            self.items.append([x, y, math.cos(ang) * spd, math.sin(ang) * spd,
                               life, life, color, random.randint(max(2, size - 2), size + 1), gravity])

    def update(self, dt):
        alive = []
        for p in self.items:
            p[0] += p[2] * dt
            p[1] += p[3] * dt
            if p[8]:
                p[3] += 600 * dt
            p[4] -= dt
            if p[4] > 0:
                alive.append(p)
        self.items = alive

    def draw(self, surf, ox=0, oy=0):
        for x, y, _, _, life, max_life, color, size, _ in self.items:
            r = max(1, int(size * life / max_life + 0.5))
            pygame.draw.circle(surf, color, (int(x + ox), int(y + oy)), r)


class FloatingText:
    def __init__(self):
        self.items = []  # [surface, x, y, 수명]

    def add(self, font, text, x, y, color, life=0.9):
        # 검은 테두리를 둘러 어떤 배경에서도 읽히게
        fg = font.render(text, True, color)
        outline = font.render(text, True, (0, 0, 0))
        img = pygame.Surface((fg.get_width() + 4, fg.get_height() + 4), pygame.SRCALPHA)
        for dx, dy in ((0, 0), (4, 0), (0, 4), (4, 4), (2, 0), (0, 2), (4, 2), (2, 4)):
            img.blit(outline, (dx, dy))
        img.blit(fg, (2, 2))
        self.items.append([img, x, y, life, life])

    def update(self, dt):
        for t in self.items:
            t[2] -= 40 * dt
            t[3] -= dt
        self.items = [t for t in self.items if t[3] > 0]

    def draw(self, surf, ox=0, oy=0):
        sw, sh = surf.get_size()
        for img, x, y, life, max_life in self.items:
            img.set_alpha(int(255 * min(1.0, life / max_life * 2)))
            rect = img.get_rect(center=(int(x + ox), int(y + oy)))
            rect.clamp_ip(pygame.Rect(0, 0, sw, sh))   # 화면 밖으로 잘리지 않게
            surf.blit(img, rect)
