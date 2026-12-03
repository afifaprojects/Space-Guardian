import unittest
from space_guardian.logic import Health, circle_collision, score_for_enemy


class Obj:
    def __init__(self, x, y, radius): self.x, self.y, self.radius = x, y, radius


class GameplayLogicTests(unittest.TestCase):
    def test_score_by_type_and_wave(self):
        self.assertEqual(score_for_enemy("scout"), 100)
        self.assertEqual(score_for_enemy("tank", 3), 320)

    def test_collision_distance(self):
        self.assertTrue(circle_collision(Obj(0, 0, 5), Obj(9, 0, 5)))
        self.assertFalse(circle_collision(Obj(0, 0, 5), Obj(11, 0, 5)))

    def test_health_damage_and_healing_are_clamped(self):
        health = Health(100, 50)
        self.assertFalse(health.damage(20))
        self.assertTrue(health.damage(80))
        health.heal(200)
        self.assertEqual(health.current, 100)


if __name__ == "__main__": unittest.main()
