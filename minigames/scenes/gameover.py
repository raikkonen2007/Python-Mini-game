"""게임 결과 화면: 점수, 최고 기록, 다시 하기."""
from __future__ import annotations

import math

import pygame

from ..app import Scene
from ..config import GRAY, WHITE, YELLOW
from .. import ui

TITLES = {
    "lose": ("GAME OVER", (240, 95, 85)),
    "timeover": ("TIME OVER", (245, 160, 70)),
    "win": ("MISSION COMPLETE", (130, 230, 130)),
}


class GameOverScene(Scene):
    def __init__(self, app, game_cls, difficulty, snapshot, result, score):
        super().__init__(app)
        self.size = snapshot.get_size()
        self.game_cls = game_cls
        self.diff = difficulty
        self.snapshot = snapshot
        ui.dim(self.snapshot, 165)
        self.result = result
        self.score = score
        self.prev_best = app.scores.get(game_cls.key, difficulty.key)
        self.new_record = app.scores.submit(game_cls.key, difficulty.key, score)
        self.t = 0.0

    def handle(self, event):
        if event.type != pygame.KEYDOWN or self.t < 0.5:   # 실수로 바로 넘기지 않도록 잠깐 대기
            return
        if event.key in (pygame.K_RETURN, pygame.K_SPACE, pygame.K_r, pygame.K_KP_ENTER):
            self.app.sounds.play("select")
            self.app.switch(self.game_cls(self.app, self.diff))
        elif event.key == pygame.K_ESCAPE:
            from .menu import MenuScene
            self.app.sounds.play("move")
            self.app.switch(MenuScene(self.app))

    def update(self, dt):
        self.t += dt

    def draw(self, surf):
        w, h = self.size
        surf.blit(self.snapshot, (0, 0))
        title, color = TITLES[self.result]
        size = 64 if len(title) < 12 else 52
        ui.text(surf, title, size, color, center=(w // 2, h // 2 - 90))
        ui.text(surf, f"{self.game_cls.title}  ·  {self.diff.label}", 26, GRAY, center=(w // 2, h // 2 - 44))
        ui.text(surf, f"SCORE  {self.score:,}", 46, WHITE, center=(w // 2, h // 2 + 4))
        if self.new_record:
            pulse = 1 + 0.08 * math.sin(self.t * 8)
            img = ui.font(int(40 * pulse)).render("NEW RECORD!", True, YELLOW)
            surf.blit(img, img.get_rect(center=(w // 2, h // 2 + 50)))
        else:
            ui.text(surf, f"BEST  {self.prev_best:,}", 30, GRAY, center=(w // 2, h // 2 + 50))
        if self.t >= 0.5:
            ui.text(surf, "ENTER  retry", 30, WHITE, center=(w // 2, h // 2 + 110))
            ui.text(surf, "ESC  menu", 30, WHITE, center=(w // 2, h // 2 + 142))
