from __future__ import annotations

from .balloon_pang import BalloonPang
from .dirty_ddong import DirtyDdong

# 메뉴에 나오는 순서: (게임 클래스, 한 줄 설명)
GAMES = [
    (DirtyDdong, "Dodge the falling poop!"),
    (BalloonPang, "Pop every balloon in time!"),
]
