"""Player, enemy, projectile and collectible sprites."""
import math
import random
import pygame
from .settings import WIDTH, HEIGHT, CYAN, PINK, GOLD, GREEN, PLAYER_SPEED, BULLET_SPEED
from .logic import Health


class Player(pygame.sprite.Sprite):
    def __init__(self):
        super().__init__()
        self.image = pygame.Surface((48, 50), pygame.SRCALPHA)
        pygame.draw.polygon(self.image, (65, 218, 255), [(24, 1), (45, 42), (24, 34), (3, 42)])
        pygame.draw.polygon(self.image, (224, 251, 255), [(24, 7), (30, 29), (24, 25), (18, 29)])
        pygame.draw.polygon(self.image, (255, 136, 66), [(17, 39), (24, 50), (31, 39)])
        self.rect = self.image.get_rect(center=(WIDTH // 2, HEIGHT - 75))
        self.x, self.y = float(self.rect.centerx), float(self.rect.centery)
        self.radius = 16
        self.health = Health()
        self.lives = 3
        self.fire_cooldown = 0.0
        self.rapid_timer = 0.0
        self.shield_timer = 0.0
        self.invulnerable = 0.0

    def update(self, dt, keys):
        dx = (keys[pygame.K_RIGHT] or keys[pygame.K_d]) - (keys[pygame.K_LEFT] or keys[pygame.K_a])
        dy = (keys[pygame.K_DOWN] or keys[pygame.K_s]) - (keys[pygame.K_UP] or keys[pygame.K_w])
        length = math.hypot(dx, dy) or 1
        self.x += dx / length * PLAYER_SPEED * dt
        self.y += dy / length * PLAYER_SPEED * dt
        self.x = max(25, min(WIDTH - 25, self.x))
        self.y = max(35, min(HEIGHT - 30, self.y))
        self.rect.center = round(self.x), round(self.y)
        self.fire_cooldown = max(0, self.fire_cooldown - dt)
        self.rapid_timer = max(0, self.rapid_timer - dt)
        self.shield_timer = max(0, self.shield_timer - dt)
        self.invulnerable = max(0, self.invulnerable - dt)

    def shoot(self):
        if self.fire_cooldown > 0:
            return []
        self.fire_cooldown = .12 if self.rapid_timer else .24
        if self.rapid_timer:
            return [Bullet(self.x - 10, self.y - 23, -BULLET_SPEED), Bullet(self.x + 10, self.y - 23, -BULLET_SPEED)]
        return [Bullet(self.x, self.y - 24, -BULLET_SPEED)]

    def hit(self, damage=25):
        if self.invulnerable or self.shield_timer:
            return False
        self.invulnerable = 1.0
        return self.health.damage(damage)


class Bullet(pygame.sprite.Sprite):
    def __init__(self, x, y, speed, friendly=True):
        super().__init__()
        self.image = pygame.Surface((6 if friendly else 8, 18), pygame.SRCALPHA)
        color = CYAN if friendly else PINK
        pygame.draw.ellipse(self.image, color, self.image.get_rect())
        self.rect = self.image.get_rect(center=(round(x), round(y)))
        self.x, self.y, self.speed = float(x), float(y), speed
        self.radius = 5
        self.friendly = friendly

    def update(self, dt):
        self.y += self.speed * dt
        self.rect.center = round(self.x), round(self.y)
        if self.rect.bottom < 0 or self.rect.top > HEIGHT:
            self.kill()


class Enemy(pygame.sprite.Sprite):
    TYPES = {"scout": ((255, 93, 131), 1, 105, 100), "weaver": ((193, 107, 255), 2, 78, 180), "tank": ((255, 164, 69), 4, 46, 300)}
    def __init__(self, kind="scout", wave=1):
        super().__init__()
        self.kind = kind if kind in self.TYPES else "scout"
        color, self.hp, base_speed, self.value = self.TYPES[self.kind]
        self.speed = base_speed + wave * 7
        size = 44 if self.kind == "tank" else 34
        self.image = pygame.Surface((size, size), pygame.SRCALPHA)
        points = [(size//2, size-2), (2, 9), (size//2, 17), (size-2, 9)]
        pygame.draw.polygon(self.image, color, points)
        pygame.draw.polygon(self.image, (255, 235, 245), [(size//2, 22), (size//2-5, 12), (size//2+5, 12)])
        self.rect = self.image.get_rect(midtop=(random.randint(35, WIDTH-35), -size))
        self.x, self.y = float(self.rect.centerx), float(self.rect.centery)
        self.radius = size * .38
        self.phase = random.random() * math.tau
        self.age = 0

    def update(self, dt):
        self.age += dt
        self.y += self.speed * dt
        if self.kind == "weaver":
            self.x += math.sin(self.age * 3 + self.phase) * 100 * dt
        self.rect.center = round(self.x), round(self.y)
        # The game controller applies a life penalty when an enemy escapes.

    def damage(self, amount=1):
        self.hp -= amount
        if self.hp <= 0:
            self.kill()
            return True
        return False


class PowerUp(pygame.sprite.Sprite):
    COLORS = {"health": GREEN, "rapid": GOLD, "shield": CYAN, "life": (255, 110, 210)}
    def __init__(self, x, y, kind=None):
        super().__init__()
        self.kind = kind or random.choice(tuple(self.COLORS))
        self.image = pygame.Surface((26, 26), pygame.SRCALPHA)
        pygame.draw.circle(self.image, self.COLORS[self.kind], (13, 13), 11, 3)
        pygame.draw.circle(self.image, self.COLORS[self.kind], (13, 13), 4)
        self.rect = self.image.get_rect(center=(round(x), round(y)))
        self.x, self.y, self.radius = float(x), float(y), 12

    def update(self, dt):
        self.y += 95 * dt
        self.rect.center = round(self.x), round(self.y)
        if self.rect.top > HEIGHT:
            self.kill()

