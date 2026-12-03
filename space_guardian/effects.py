"""Starfield, particles and lightweight procedural audio."""
import math
import random
import pygame
from .settings import WIDTH, HEIGHT


class Starfield:
    def __init__(self, count=100):
        self.stars = [[random.randrange(WIDTH), random.randrange(HEIGHT), random.choice((.5, 1, 1.5)), random.uniform(20, 85)] for _ in range(count)]

    def update(self, dt):
        for star in self.stars:
            star[1] += star[3] * dt
            if star[1] > HEIGHT:
                star[0], star[1] = random.randrange(WIDTH), 0

    def draw(self, surface):
        for x, y, size, speed in self.stars:
            c = min(255, int(105 + speed * 1.2))
            pygame.draw.circle(surface, (c, c, min(255, c+25)), (int(x), int(y)), max(1, int(size)))


class Particle:
    def __init__(self, x, y, color):
        angle, speed = random.random() * math.tau, random.uniform(45, 220)
        self.x, self.y = x, y
        self.vx, self.vy = math.cos(angle)*speed, math.sin(angle)*speed
        self.life = self.max_life = random.uniform(.25, .7)
        self.color = color

    def update(self, dt):
        self.x += self.vx * dt; self.y += self.vy * dt
        self.vx *= .96; self.vy *= .96; self.life -= dt

    def draw(self, surface):
        if self.life > 0:
            pygame.draw.circle(surface, self.color, (int(self.x), int(self.y)), max(1, int(3*self.life/self.max_life)))


class SoundBank:
    """Generate short tones in memory; gracefully mute if mixer is unavailable."""
    def __init__(self):
        self.enabled = False
        self.sounds = {}
        try:
            if not pygame.mixer.get_init():
                pygame.mixer.init(frequency=22050, size=-16, channels=1, buffer=512)
            self.enabled = True
            for name, freq in (("shot", 760), ("hit", 180), ("power", 980), ("boom", 95)):
                self.sounds[name] = self._tone(freq, .09 if name != "boom" else .22)
            self.music = self._ambient()
            self.music.set_volume(.12)
            self.music.play(loops=-1)
        except pygame.error:
            pass

    @staticmethod
    def _tone(freq, duration):
        import array
        rate = 22050
        samples = array.array("h", (int(8500 * math.sin(2*math.pi*freq*i/rate) * (1-i/(rate*duration))) for i in range(int(rate*duration))))
        return pygame.mixer.Sound(buffer=samples.tobytes())

    @staticmethod
    def _ambient():
        import array
        rate, duration = 22050, 3
        samples = array.array("h")
        for i in range(rate * duration):
            t = i / rate
            fade = min(1, i / 500, (rate * duration - i) / 500)
            value = (math.sin(2*math.pi*55*t) + .45*math.sin(2*math.pi*82.4*t) + .2*math.sin(2*math.pi*110*t))
            samples.append(int(2500 * value * fade))
        return pygame.mixer.Sound(buffer=samples.tobytes())

    def play(self, name):
        if self.enabled and name in self.sounds:
            self.sounds[name].play()

