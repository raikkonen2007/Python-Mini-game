"""창 관리와 메인 루프. 장면(Scene)을 바꿔 가며 화면을 그립니다."""
from __future__ import annotations

import asyncio
import sys

import pygame

from .audio import Sounds
from .config import DARK, FPS, WINDOW_SIZE, WHITE
from .storage import HighScores
from . import ui


class Scene:
    """모든 화면(메뉴, 게임, 게임 오버)의 기본 형태."""
    size = (640, 480)   # 이 장면의 논리 해상도. 창 크기에 맞춰 확대해서 보여 줍니다.

    def __init__(self, app: "App"):
        self.app = app

    def handle(self, event): ...
    def update(self, dt): ...
    def draw(self, surf): ...


class App:
    def __init__(self):
        pygame.init()
        pygame.display.set_caption("Python Mini Games")
        # 웹(pygbag)에서는 크기 변경 옵션을 쓰면 화면이 작게 고정되므로 고정 크기로 엽니다
        flags = 0 if sys.platform == "emscripten" else pygame.RESIZABLE
        self.window = pygame.display.set_mode(WINDOW_SIZE, flags)
        self.clock = pygame.time.Clock()
        self.sounds = Sounds()
        self.scores = HighScores()
        self.scene: Scene | None = None
        self.canvas: pygame.Surface | None = None
        self.running = True
        self.menu_choice = [0, 1]   # 마지막으로 고른 [게임, 난이도] (메뉴로 돌아왔을 때 유지)
        self._toast = ("", 0.0)

    def switch(self, scene: Scene):
        self.scene = scene
        if self.canvas is None or self.canvas.get_size() != scene.size:
            self.canvas = pygame.Surface(scene.size)

    def toast(self, msg, time=1.2):
        self._toast = (msg, time)

    async def run(self, first_scene: Scene):
        self.switch(first_scene)
        while self.running:
            dt = min(self.clock.tick(FPS) / 1000, 1 / 20)
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.running = False
                elif event.type == pygame.KEYDOWN and event.key == pygame.K_m:
                    self.toast("SOUND ON" if self.sounds.toggle() else "SOUND OFF")
                else:
                    self.scene.handle(event)
            self.scene.update(dt)
            self.scene.draw(self.canvas)
            self._draw_toast(dt)
            self._present()
            await asyncio.sleep(0)   # 웹(pygbag)에서도 돌아가도록 매 프레임 양보
        pygame.quit()

    def _draw_toast(self, dt):
        msg, time = self._toast
        if time > 0:
            w, _ = self.canvas.get_size()
            ui.text(self.canvas, msg, 28, WHITE, topright=(w - 12, 12))
            self._toast = (msg, time - dt)

    def _present(self):
        """논리 화면을 창 크기에 맞춰 비율 유지 확대 (남는 부분은 검은 여백)."""
        ww, wh = self.window.get_size()
        cw, ch = self.canvas.get_size()
        scale = min(ww / cw, wh / ch)
        size = (int(cw * scale), int(ch * scale))
        self.window.fill(DARK)
        self.window.blit(pygame.transform.smoothscale(self.canvas, size),
                         ((ww - size[0]) // 2, (wh - size[1]) // 2))
        pygame.display.flip()
