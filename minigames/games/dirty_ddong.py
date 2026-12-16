"""Dirty DDong — 하늘에서 떨어지는 똥을 피하는 게임."""
from __future__ import annotations

import random

import pygame

from .base import GameScene, load_image, move_input
from ..config import WHITE, YELLOW
from .. import ui

DODGES_PER_LEVEL = 10      # 이만큼 피하면 레벨 업
PLAYER_SPEED = 420         # px/s
BASE_FALL = 300            # 원본: 30FPS에서 프레임당 10px


class DirtyDdong(GameScene):
    key = "dirty_ddong"
    title = "DIRTY DDONG"
    size = (480, 640)

    def __init__(self, app, difficulty):
        super().__init__(app, difficulty)
        self.bg = load_image("dirty_ddong", "background.png")
        self.player = load_image("dirty_ddong", "sprite.png")
        self.poop = load_image("dirty_ddong", "enemy.png")
        # 투명한 여백까지 충돌로 치지 않도록 픽셀 단위 충돌 판정
        self.player_mask = pygame.mask.from_surface(self.player)
        self.poop_mask = pygame.mask.from_surface(self.poop)

        w, h = self.size
        self.px = (w - self.player.get_width()) / 2
        self.py = h - self.player.get_height()
        self.facing = 1
        self.poops = []            # [x, y, 낙하 속도]
        self.dodged = 0
        self.level = 1
        self.spawn_timer = 0.4

    # ── 난이도 ──
    def max_poops(self):
        return min(1 + self.diff.extra + (self.level - 1) // 2, 7)

    def fall_speed(self):
        boost = min(2.0, 1 + 0.09 * self.diff.ramp * (self.level - 1))   # 최대 2배까지만
        return BASE_FALL * self.diff.speed * boost * random.uniform(0.85, 1.15)

    # ── 진행 ──
    def step(self, dt):
        w, h = self.size
        d = move_input()
        if d:
            self.facing = d
        self.px = max(0, min(w - self.player.get_width(), self.px + d * PLAYER_SPEED * dt))

        self.spawn_timer -= dt
        if self.spawn_timer <= 0 and len(self.poops) < self.max_poops():
            x = random.randint(0, w - self.poop.get_width())
            self.poops.append([x, -self.poop.get_height(), self.fall_speed()])
            self.spawn_timer = random.uniform(0.25, 0.7) / self.diff.speed

        alive = []
        for p in self.poops:
            p[1] += p[2] * dt
            if p[1] > h:
                self.on_dodge()
                continue
            offset = (int(p[0] - self.px), int(p[1] - self.py))
            if self.player_mask.overlap(self.poop_mask, offset):
                self.on_hit(p)
                return
            alive.append(p)
        self.poops = alive

    def on_dodge(self):
        self.dodged += 1
        self.score += round(10 * self.diff.score_mult)
        self.app.sounds.play("dodge")
        new_level = 1 + self.dodged // DODGES_PER_LEVEL
        if new_level > self.level:
            self.level = new_level
            self.app.sounds.play("levelup")
            w, h = self.size
            self.floats.add(ui.font(54), f"LEVEL {self.level}", w / 2, h / 2 - 60, YELLOW, 1.3)

    def on_hit(self, poop):
        cx = self.px + self.player.get_width() / 2
        cy = self.py + 20
        self.app.sounds.play("splat")
        self.app.sounds.play("gameover")
        self.shake.start(12, 0.45)
        self.particles.burst(cx, cy, (120, 72, 30), count=36, speed=320, size=6)
        self.particles.burst(cx, cy, (170, 110, 50), count=18, speed=220, size=4)
        self.floats.add(ui.font(64), "EWWW!", cx, cy - 40, (150, 230, 60), 1.4)
        self.end("lose", 1.4)

    # ── 그리기 ──
    def render(self, surf, ox, oy):
        surf.blit(self.bg, (ox, oy))
        player = self.player if self.facing > 0 else pygame.transform.flip(self.player, True, False)
        surf.blit(player, (self.px + ox, self.py + oy))
        for x, y, _ in self.poops:
            surf.blit(self.poop, (x + ox, y + oy))

    def hud(self, surf):
        w, _ = self.size
        ui.text(surf, f"SCORE {self.score:,}", 34, WHITE, topleft=(12, 10))
        ui.text(surf, f"LV {self.level}", 34, YELLOW, topright=(w - 12, 10))
        ui.text(surf, self.diff.label, 24, self.diff.color, topright=(w - 12, 40))
