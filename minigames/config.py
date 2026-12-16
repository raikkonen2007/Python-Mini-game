"""경로, 화면, 난이도 같은 공통 설정."""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"

WINDOW_SIZE = (960, 720)   # 창 크기 (게임 화면은 비율을 유지한 채 맞춰서 확대)
FPS = 60

# 색상
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
YELLOW = (255, 220, 70)
GRAY = (150, 150, 160)
DARK = (22, 24, 34)


@dataclass(frozen=True)
class Difficulty:
    key: str
    label: str
    color: tuple
    speed: float        # 낙하·이동 속도 배율
    ramp: float         # 플레이하면서 빨라지는 정도
    extra: int          # 똥: 동시에 떨어지는 수 보정 / 풍선: 처음 풍선 수 보정
    time_limit: int     # 풍선팡 제한 시간(초)
    max_shots: int      # 풍선팡 동시에 쏠 수 있는 화살 수
    score_mult: float   # 점수 배율


DIFFICULTIES = [
    Difficulty("easy", "EASY", (110, 205, 120), 0.85, 0.7, 0, 120, 3, 1.0),
    Difficulty("normal", "NORMAL", (245, 200, 90), 1.0, 1.0, 1, 100, 2, 1.5),
    Difficulty("hard", "HARD", (240, 95, 85), 1.2, 1.4, 2, 90, 1, 2.0),
]
