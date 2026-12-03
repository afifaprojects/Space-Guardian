"""Small, pygame-independent gameplay rules for easier testing."""
from dataclasses import dataclass


def score_for_enemy(enemy_type: str, wave: int = 1) -> int:
    """Return score award, with a modest wave-scaled bonus."""
    base = {"scout": 100, "weaver": 180, "tank": 300, "boss": 1200}.get(enemy_type, 50)
    return base + max(0, wave - 1) * 10


def circle_collision(a, b) -> bool:
    """Collision test for objects exposing x, y and radius."""
    dx, dy = a.x - b.x, a.y - b.y
    return dx * dx + dy * dy <= (a.radius + b.radius) ** 2


@dataclass
class Health:
    maximum: int = 100
    current: int = 100

    def damage(self, amount: int) -> bool:
        """Apply damage; return True if this hit depleted health."""
        self.current = max(0, self.current - max(0, amount))
        return self.current == 0

    def heal(self, amount: int) -> None:
        self.current = min(self.maximum, self.current + max(0, amount))

