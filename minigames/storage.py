"""최고 점수 저장.

- PC: 사용자 홈 폴더의 .python-mini-game/scores.json
- 웹(pygbag): 브라우저 localStorage
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

_FILE = Path.home() / ".python-mini-game" / "scores.json"
_WEB_KEY = "python-mini-game-scores"
WEB = sys.platform == "emscripten"


def _web_storage():
    import platform   # pygbag에서는 브라우저 window에 접근하는 모듈로 바뀝니다
    return platform.window.localStorage


class HighScores:
    def __init__(self, path: Path = _FILE):
        self.path = path
        self.data = self._load()

    def _load(self) -> dict:
        try:
            raw = _web_storage().getItem(_WEB_KEY) if WEB else self.path.read_text(encoding="utf-8")
            return json.loads(raw) if raw else {}
        except Exception:
            return {}

    def _save(self):
        raw = json.dumps(self.data, indent=2)
        try:
            if WEB:
                _web_storage().setItem(_WEB_KEY, raw)
            else:
                self.path.parent.mkdir(parents=True, exist_ok=True)
                self.path.write_text(raw, encoding="utf-8")
        except Exception:
            pass  # 저장할 수 없는 환경에서는 이번 실행 동안만 유지

    def get(self, game: str, difficulty: str) -> int:
        return int(self.data.get(game, {}).get(difficulty, 0))

    def submit(self, game: str, difficulty: str, score: int) -> bool:
        """새 기록이면 저장하고 True를 돌려줍니다."""
        if score <= self.get(game, difficulty):
            return False
        self.data.setdefault(game, {})[difficulty] = int(score)
        self._save()
        return True
