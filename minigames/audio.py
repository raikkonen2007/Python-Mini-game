"""효과음을 코드로 합성합니다. 별도 사운드 파일이 필요 없습니다."""
from __future__ import annotations

import math
import random
from array import array

import pygame

SAMPLE_RATE = 22050


def _synth(segments, volume=0.35, noise=0.0, wave="square"):
    """segments: [(시작 주파수, 끝 주파수, 길이(초)), ...] 를 이어 붙여 파형 생성."""
    samples = []
    phase = 0.0
    for f0, f1, dur in segments:
        n = max(1, int(SAMPLE_RATE * dur))
        attack = min(n, int(SAMPLE_RATE * 0.004))
        for i in range(n):
            t = i / n
            freq = f0 + (f1 - f0) * t
            phase += freq / SAMPLE_RATE
            if wave == "square":
                v = 1.0 if (phase % 1.0) < 0.5 else -1.0
            elif wave == "triangle":
                p = phase % 1.0
                v = 4 * p - 1 if p < 0.5 else 3 - 4 * p
            else:
                v = math.sin(2 * math.pi * phase)
            if noise:
                v = v * (1 - noise) + random.uniform(-1, 1) * noise
            env = (i / attack if i < attack else 1.0) * (1 - t) ** 1.6
            samples.append(v * env * volume)
    return samples


class Sounds:
    """이름으로 효과음을 재생합니다. 오디오 장치가 없으면 조용히 무시합니다."""

    def __init__(self):
        self.enabled = True
        self.bank: dict[str, pygame.mixer.Sound] = {}
        try:
            if not pygame.mixer.get_init():
                pygame.mixer.init(SAMPLE_RATE, -16, 1, 512)
            _, _, channels = pygame.mixer.get_init()
        except Exception:   # 오디오 장치가 없거나 브라우저에서 막힌 경우
            return

        recipes = {
            "move": _synth([(660, 660, 0.04)], 0.18),
            "select": _synth([(660, 660, 0.05), (990, 990, 0.08)], 0.25),
            "pause": _synth([(520, 390, 0.08)], 0.2, wave="triangle"),
            "dodge": _synth([(1250, 1500, 0.035)], 0.08, wave="sine"),
            "levelup": _synth([(523, 523, 0.07), (659, 659, 0.07), (784, 784, 0.07), (1047, 1047, 0.14)], 0.25),
            "splat": _synth([(220, 50, 0.35)], 0.55, noise=0.55),
            "gameover": _synth([(440, 330, 0.18), (330, 247, 0.18), (247, 110, 0.4)], 0.3, wave="triangle"),
            "shoot": _synth([(1400, 380, 0.09)], 0.16),
            "pop": _synth([(380, 1100, 0.06)], 0.35, noise=0.45, wave="sine"),
            "clear": _synth([(523, 523, 0.09), (659, 659, 0.09), (784, 784, 0.09), (1047, 1047, 0.09),
                             (784, 784, 0.07), (1047, 1047, 0.3)], 0.25, wave="triangle"),
            "tick": _synth([(1800, 1800, 0.025)], 0.12, wave="sine"),
        }
        for name, samples in recipes.items():
            pcm = array("h", (int(max(-1.0, min(1.0, s)) * 32767) for s in samples))
            if channels == 2:
                stereo = array("h")
                for s in pcm:
                    stereo.extend((s, s))
                pcm = stereo
            try:
                self.bank[name] = pygame.mixer.Sound(buffer=pcm.tobytes())
            except Exception:
                pass   # 소리를 만들 수 없는 환경이면 그 소리만 빼고 게임은 계속

    def play(self, name: str):
        if self.enabled and name in self.bank:
            self.bank[name].play()

    def toggle(self):
        self.enabled = not self.enabled
        return self.enabled
