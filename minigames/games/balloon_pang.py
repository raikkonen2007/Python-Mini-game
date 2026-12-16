"""Balloon Pang — 튀어 다니는 풍선을 쏴서 쪼개는 게임."""
from __future__ import annotations

import random

import pygame

from .base import GameScene, load_image, move_input
from ..config import WHITE, YELLOW
from .. import ui

PLAYER_SPEED = 260                     # px/s
ARROW_SPEED = 520                      # px/s
BOUNCE_SPEED = [-540, -450, -360, -270]  # 크기별 바닥에서 튀어 오르는 속도 (원본 값 × 30FPS)
SIDE_SPEED = 90
GRAVITY = 450
POP_SCORE = [50, 100, 150, 200]        # 작은 풍선일수록 높은 점수


class Balloon:
    def __init__(self, x, y, size, vx, vy):
        self.x, self.y, self.size, self.vx, self.vy = x, y, size, vx, vy


class BalloonPang(GameScene):
    key = "balloon_pang"
    title = "BALLOON PANG"
    size = (640, 480)

    def __init__(self, app, difficulty):
        super().__init__(app, difficulty)
        self.bg = load_image("balloon_pang", "background.jpg")
        self.stage = load_image("balloon_pang", "stage.png")
        self.player = load_image("balloon_pang", "char.png")
        self.arrow = load_image("balloon_pang", "weapon.png")
        self.balloon_imgs = [load_image("balloon_pang", f"balloon{i}.png") for i in range(1, 5)]
        self.balloon_masks = [pygame.mask.from_surface(img) for img in self.balloon_imgs]
        self.player_mask = pygame.mask.from_surface(self.player)
        self.arrow_mask = pygame.mask.from_surface(self.arrow)
        # 터질 때 파티클 색 = 풍선 가운데 색
        self.balloon_colors = [img.get_at((img.get_width() // 2, img.get_height() // 3))[:3]
                               for img in self.balloon_imgs]

        w, h = self.size
        self.floor = h - self.stage.get_height()
        self.px = (w - self.player.get_width()) / 2
        self.py = self.floor - self.player.get_height()
        self.arrows = []            # [x, y]
        self.time_left = float(difficulty.time_limit)
        self.last_tick = int(self.time_left)

        # 난이도에 따라 큰 풍선 1~3개로 시작
        s = difficulty.speed
        count = 1 + difficulty.extra
        self.balloons: list[Balloon] = []
        for i in range(count):
            x = 40 + i * (w - 240) / (count - 1) if count > 1 else 50
            direction = 1 if i % 2 == 0 else -1
            self.balloons.append(Balloon(x, 50 + random.randint(0, 30), 0, SIDE_SPEED * s * direction, -180 * s))

    # ── 입력 ──
    def on_event(self, event):
        if event.key in (pygame.K_SPACE, pygame.K_UP, pygame.K_w):
            if len(self.arrows) < self.diff.max_shots:
                x = self.px + (self.player.get_width() - self.arrow.get_width()) / 2
                self.arrows.append([x, self.py])
                self.app.sounds.play("shoot")

    # ── 진행 ──
    def step(self, dt):
        w, _ = self.size
        s = self.diff.speed
        self.px = max(0, min(w - self.player.get_width(), self.px + move_input() * PLAYER_SPEED * dt))

        for a in self.arrows:
            a[1] -= ARROW_SPEED * dt
        self.arrows = [a for a in self.arrows if a[1] + self.arrow.get_height() > 0]

        # 속도는 s배, 중력은 s²배 → 같은 궤적을 더 빠르게 움직임
        for b in self.balloons:
            img = self.balloon_imgs[b.size]
            bw, bh = img.get_size()
            b.x += b.vx * dt
            if b.x < 0 or b.x > w - bw:
                b.x = max(0, min(w - bw, b.x))
                b.vx = -b.vx
            b.vy += GRAVITY * s * s * dt
            b.y += b.vy * dt
            if b.y >= self.floor - bh:
                b.y = self.floor - bh
                b.vy = BOUNCE_SPEED[b.size] * s

        self.check_hits()
        if self.result:
            return

        if not self.balloons:
            bonus = int(self.time_left) * round(10 * self.diff.score_mult)
            self.score += bonus
            w, h = self.size
            self.floats.add(ui.font(44), f"TIME BONUS +{bonus:,}", w / 2, h / 2, YELLOW, 1.6)
            self.app.sounds.play("clear")
            self.end("win", 1.8)
            return

        self.time_left -= dt
        if self.time_left <= 10 and int(self.time_left) < self.last_tick:
            self.app.sounds.play("tick")
        self.last_tick = int(self.time_left)
        if self.time_left <= 0:
            self.time_left = 0
            self.app.sounds.play("gameover")
            self.end("timeover", 1.0)

    def check_hits(self):
        for b in list(self.balloons):
            mask = self.balloon_masks[b.size]
            # 풍선 ↔ 플레이어
            if mask.overlap(self.player_mask, (int(self.px - b.x), int(self.py - b.y))):
                self.app.sounds.play("splat")
                self.app.sounds.play("gameover")
                self.shake.start(10, 0.4)
                cx, cy = self.px + self.player.get_width() / 2, self.py + 20
                self.particles.burst(cx, cy, (255, 240, 200), count=24, speed=260)
                self.end("lose", 1.4)
                return
            # 풍선 ↔ 화살
            for a in self.arrows:
                if mask.overlap(self.arrow_mask, (int(a[0] - b.x), int(a[1] - b.y))):
                    self.arrows.remove(a)
                    self.pop(b)
                    break

    def pop(self, b):
        img = self.balloon_imgs[b.size]
        cx, cy = b.x + img.get_width() / 2, b.y + img.get_height() / 2
        self.balloons.remove(b)
        points = round(POP_SCORE[b.size] * self.diff.score_mult)
        self.score += points
        self.app.sounds.play("pop")
        self.particles.burst(cx, cy, self.balloon_colors[b.size],
                             count=14 + (3 - b.size) * 8, speed=160 + (3 - b.size) * 60, size=5 - b.size // 2)
        self.floats.add(ui.font(30), f"+{points}", cx, cy, WHITE, 0.7)
        if b.size < 3:
            child = self.balloon_imgs[b.size + 1]
            nx = cx - child.get_width() / 2
            ny = cy - child.get_height() / 2
            s = self.diff.speed
            for direction in (-1, 1):
                self.balloons.append(Balloon(nx, ny, b.size + 1, SIDE_SPEED * s * direction, -180 * s))

    # ── 그리기 ──
    def render(self, surf, ox, oy):
        surf.blit(self.bg, (ox, oy))
        for x, y in self.arrows:
            surf.blit(self.arrow, (x + ox, y + oy))
        surf.blit(self.stage, (ox, self.floor + oy))
        surf.blit(self.player, (self.px + ox, self.py + oy))
        for b in self.balloons:
            surf.blit(self.balloon_imgs[b.size], (b.x + ox, b.y + oy))

    def hud(self, surf):
        w, _ = self.size
        ui.text(surf, f"SCORE {self.score:,}", 32, WHITE, topleft=(12, 10))
        t = max(0, int(self.time_left + 0.999))
        color = (255, 90, 80) if t <= 10 else WHITE
        ui.text(surf, f"TIME {t}", 32, color, topright=(w - 12, 10))
        ui.text(surf, self.diff.label, 24, self.diff.color, topright=(w - 12, 38))
