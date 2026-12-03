"""Local high-score persistence."""
import json
from pathlib import Path


class ScoreStore:
    def __init__(self, path="highscore.json"):
        self.path = Path(path)

    def load(self) -> int:
        try:
            data = json.loads(self.path.read_text(encoding="utf-8"))
            return max(0, int(data.get("high_score", 0)))
        except (OSError, ValueError, TypeError, json.JSONDecodeError):
            return 0

    def save(self, score: int) -> None:
        try:
            self.path.parent.mkdir(parents=True, exist_ok=True)
            self.path.write_text(json.dumps({"high_score": max(0, int(score))}, indent=2), encoding="utf-8")
        except OSError:
            # A read-only install should still allow the game to run.
            pass

