"""최고 점수 저장 (사용자 홈 폴더의 .python-mini-game/scores.json)."""
import json
from pathlib import Path

_FILE = Path.home() / ".python-mini-game" / "scores.json"


class HighScores:
    def __init__(self, path: Path = _FILE):
        self.path = path
        try:
            self.data = json.loads(self.path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            self.data = {}

    def get(self, game: str, difficulty: str) -> int:
        return int(self.data.get(game, {}).get(difficulty, 0))

    def submit(self, game: str, difficulty: str, score: int) -> bool:
        """새 기록이면 저장하고 True를 돌려줍니다."""
        if score <= self.get(game, difficulty):
            return False
        self.data.setdefault(game, {})[difficulty] = int(score)
        try:
            self.path.parent.mkdir(parents=True, exist_ok=True)
            self.path.write_text(json.dumps(self.data, indent=2), encoding="utf-8")
        except OSError:
            pass  # 저장할 수 없는 환경(웹 등)에서는 이번 실행 동안만 유지
        return True
