"""두 게임이 함께 쓰는 틀: 일시정지, 효과, 게임 종료 처리."""
from __future__ import annotations

import pygame

from ..app import Scene
from ..config import ASSETS, Difficulty, WHITE, YELLOW
from ..effects import FloatingText, Particles, Shake
from .. import ui


def load_image(game: str, name: str) -> pygame.Surface:
    return pygame.image.load(str(ASSETS / game / name)).convert_alpha()


def move_input() -> int:
    """좌우 입력: -1(왼쪽) 0 1(오른쪽). 두 키를 같이 눌러도 자연스럽게 처리됩니다."""
    keys = pygame.key.get_pressed()
    left = keys[pygame.K_LEFT] or keys[pygame.K_a]
    right = keys[pygame.K_RIGHT] or keys[pygame.K_d]
    return int(right) - int(left)


class GameScene(Scene):
    key = ""      # 점수 저장용 이름
    title = ""

    def __init__(self, app, difficulty: Difficulty):
        super().__init__(app)
        self.diff = difficulty
        self.score = 0
        self.paused = False
        self.result = None          # "lose" / "win" / "timeover"
        self.end_delay = 0.0
        self.shake = Shake()
        self.particles = Particles()
        self.floats = FloatingText()

    # ── 각 게임이 구현 ──
    def on_event(self, event): ...
    def step(self, dt): ...
    def render(self, surf, ox, oy): ...
    def hud(self, surf): ...

    # ── 공통 흐름 ──
    def end(self, result: str, delay=1.2):
        if self.result is None:
            self.result = result
            self.end_delay = delay

    def handle(self, event):
        if event.type != pygame.KEYDOWN:
            return
        if self.paused:
            if event.key in (pygame.K_p, pygame.K_RETURN, pygame.K_SPACE):
                self.paused = False
                self.app.sounds.play("pause")
            elif event.key == pygame.K_ESCAPE:
                from ..scenes.menu import MenuScene
                self.app.switch(MenuScene(self.app))
            return
        if self.result is None and event.key in (pygame.K_p, pygame.K_ESCAPE):
            self.paused = True
            self.app.sounds.play("pause")
            return
        if self.result is None:
            self.on_event(event)

    def update(self, dt):
        if self.paused:
            return
        self.shake.update(dt)
        self.particles.update(dt)
        self.floats.update(dt)
        if self.result is not None:
            self.end_delay -= dt
            if self.end_delay <= 0:
                from ..scenes.gameover import GameOverScene
                snapshot = pygame.Surface(self.size)
                self.render(snapshot, 0, 0)
                self.particles.draw(snapshot)
                self.app.switch(GameOverScene(self.app, type(self), self.diff, snapshot,
                                              self.result, int(self.score)))
            return
        self.step(dt)

    def draw(self, surf):
        ox, oy = self.shake.offset()
        self.render(surf, ox, oy)
        self.particles.draw(surf, ox, oy)
        self.floats.draw(surf, ox, oy)
        self.hud(surf)
        if self.paused:
            ui.dim(surf)
            w, h = self.size
            ui.text(surf, "PAUSED", 72, YELLOW, center=(w // 2, h // 2 - 30))
            ui.text(surf, "P / ENTER  resume", 30, WHITE, center=(w // 2, h // 2 + 30))
            ui.text(surf, "ESC  menu", 30, WHITE, center=(w // 2, h // 2 + 62))
