"""시작 메뉴: 게임과 난이도를 고르고 시작합니다."""
from __future__ import annotations

import math
import sys

import pygame

from ..app import Scene
from ..config import DIFFICULTIES, GRAY, WHITE, YELLOW
from ..games import GAMES
from ..games.base import load_image
from .. import ui

CARD_W, CARD_H = 250, 200
CARD_Y = 108
THUMB_H = 130


def _thumbnail(game_cls) -> pygame.Surface:
    """게임 장면 하나를 꾸며서 카드 크기로 잘라 낸 미리보기."""
    w, h = game_cls.size
    scene = pygame.Surface((w, h))
    if game_cls.key == "dirty_ddong":
        scene.blit(load_image("dirty_ddong", "background.png"), (0, 0))
        player = load_image("dirty_ddong", "sprite.png")
        poop = load_image("dirty_ddong", "enemy.png")
        scene.blit(player, (w / 2 - 35, h - player.get_height()))
        for x, y in ((60, h - 330), (300, h - 260), (170, h - 420)):
            scene.blit(poop, (x, y))
    else:
        scene.blit(load_image("balloon_pang", "background.jpg"), (0, 0))
        stage = load_image("balloon_pang", "stage.png")
        scene.blit(stage, (0, h - stage.get_height()))
        player = load_image("balloon_pang", "char.png")
        scene.blit(player, (w / 2 - 16, h - stage.get_height() - player.get_height()))
        for i, (x, y) in enumerate(((80, 120), (400, 200), (300, 300))):
            scene.blit(load_image("balloon_pang", f"balloon{i + 1}.png"), (x, y))
    # 카드 비율에 맞춰 아래쪽(플레이어가 있는 부분)을 기준으로 채우기
    tw, th = CARD_W - 16, THUMB_H
    scale = max(tw / w, th / h)
    big = pygame.transform.smoothscale(scene, (int(w * scale), int(h * scale)))
    crop = pygame.Rect(0, 0, tw, th)
    crop.midbottom = (big.get_width() // 2, big.get_height())
    return big.subsurface(crop).copy()


class MenuScene(Scene):
    size = (640, 480)

    def __init__(self, app):
        super().__init__(app)
        self.thumbs = [_thumbnail(cls) for cls, _ in GAMES]
        self.game_idx, self.diff_idx = app.menu_choice
        self.row = 0        # 0 = 게임 고르기, 1 = 난이도 고르기
        self.t = 0.0

    def handle(self, event):
        if event.type != pygame.KEYDOWN:
            return
        sounds = self.app.sounds
        if event.key in (pygame.K_LEFT, pygame.K_a, pygame.K_RIGHT, pygame.K_d):
            step = -1 if event.key in (pygame.K_LEFT, pygame.K_a) else 1
            if self.row == 0:
                self.game_idx = (self.game_idx + step) % len(GAMES)
            else:
                self.diff_idx = (self.diff_idx + step) % len(DIFFICULTIES)
            sounds.play("move")
        elif event.key in (pygame.K_UP, pygame.K_w, pygame.K_DOWN, pygame.K_s, pygame.K_TAB):
            self.row = 1 - self.row
            sounds.play("move")
        elif event.key in (pygame.K_RETURN, pygame.K_SPACE, pygame.K_KP_ENTER):
            sounds.play("select")
            self.app.menu_choice = [self.game_idx, self.diff_idx]
            game_cls, _ = GAMES[self.game_idx]
            self.app.switch(game_cls(self.app, DIFFICULTIES[self.diff_idx]))
        elif event.key == pygame.K_ESCAPE and sys.platform != "emscripten":
            self.app.running = False

    def update(self, dt):
        self.t += dt

    def draw(self, surf):
        w, h = self.size
        # 세로 그라데이션 배경
        for y in range(h):
            k = y / h
            surf.fill((int(28 + 20 * k), int(30 + 12 * k), int(52 + 30 * k)), (0, y, w, 1))

        bob = math.sin(self.t * 2.4) * 3
        ui.text(surf, "PYTHON MINI GAMES", 64, YELLOW, center=(w // 2, 52 + bob))

        gap = (w - 2 * CARD_W) // 3
        for i, ((cls, blurb), thumb) in enumerate(zip(GAMES, self.thumbs)):
            x = gap + i * (CARD_W + gap)
            card = pygame.Rect(x, CARD_Y, CARD_W, CARD_H)
            chosen = i == self.game_idx
            pygame.draw.rect(surf, (48, 52, 80) if chosen else (36, 38, 58), card, border_radius=12)
            surf.blit(thumb, (x + 8, CARD_Y + 8))
            if not chosen:
                ui.dim(surf.subsurface(pygame.Rect(x + 8, CARD_Y + 8, *thumb.get_size())), 110)
            ui.text(surf, cls.title, 32, WHITE if chosen else GRAY, center=(card.centerx, CARD_Y + THUMB_H + 30))
            ui.text(surf, blurb, 21, GRAY, center=(card.centerx, CARD_Y + THUMB_H + 54), shadow=False)
            if chosen:
                border = YELLOW if self.row == 0 else (200, 200, 120)
                pygame.draw.rect(surf, border, card, 4 if self.row == 0 else 2, border_radius=12)

        # 난이도 선택
        y = 352
        pill_w = 130
        start = (w - 3 * pill_w - 2 * 16) // 2
        for i, d in enumerate(DIFFICULTIES):
            rect = pygame.Rect(start + i * (pill_w + 16), y - 18, pill_w, 38)
            chosen = i == self.diff_idx
            pygame.draw.rect(surf, d.color if chosen else (52, 55, 78), rect, border_radius=19)
            ui.text(surf, d.label, 30, (20, 20, 28) if chosen else GRAY, center=rect.center, shadow=False)
            if chosen and self.row == 1:
                pygame.draw.rect(surf, WHITE, rect.inflate(8, 8), 3, border_radius=23)

        game_cls, _ = GAMES[self.game_idx]
        best = self.app.scores.get(game_cls.key, DIFFICULTIES[self.diff_idx].key)
        ui.text(surf, f"BEST  {best:,}" if best else "BEST  -", 30, WHITE, center=(w // 2, 404))

        blink = (math.sin(self.t * 4) + 1) / 2
        prompt = (int(200 + 55 * blink),) * 3
        ui.text(surf, "PRESS ENTER TO START", 30, prompt, center=(w // 2, 438))
        ui.text(surf, "ARROWS select    M sound    P pause    ESC quit", 20, GRAY,
                center=(w // 2, 466), shadow=False)
