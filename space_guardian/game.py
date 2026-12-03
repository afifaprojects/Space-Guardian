"""Game loop and screen state controller."""
import random
import pygame
from .settings import *
from .entities import Player, Enemy, Bullet, PowerUp
from .effects import Starfield, Particle, SoundBank
from .logic import circle_collision, score_for_enemy
from .storage import ScoreStore


class SpaceGuardian:
    MENU, INSTRUCTIONS, HIGHSCORES, PLAYING, PAUSED, GAME_OVER = range(6)

    def __init__(self):
        pygame.init()
        pygame.display.set_caption(TITLE)
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        self.clock = pygame.time.Clock()
        self.font = pygame.font.Font(None, 30)
        self.small = pygame.font.Font(None, 22)
        self.big = pygame.font.Font(None, 76)
        self.medium = pygame.font.Font(None, 42)
        self.stars = Starfield()
        self.sounds = SoundBank()
        self.store = ScoreStore()
        self.high_score = self.store.load()
        self.state = self.MENU
        self.score = self.wave = self.kills = 0
        self.player = None
        self.enemies = pygame.sprite.Group()
        self.bullets = pygame.sprite.Group()
        self.enemy_bullets = pygame.sprite.Group()
        self.powerups = pygame.sprite.Group()
        self.particles = []
        self.spawn_timer = self.power_timer = 0
        self.menu_items = [("START MISSION", self.start_game), ("HOW TO PLAY", lambda: self.set_state(self.INSTRUCTIONS)), ("HIGH SCORES", lambda: self.set_state(self.HIGHSCORES)), ("QUIT", self.quit)]

    def set_state(self, state):
        self.state = state

    def start_game(self):
        self.score, self.wave, self.kills = 0, 1, 0
        self.player = Player()
        self.enemies.empty(); self.bullets.empty(); self.enemy_bullets.empty(); self.powerups.empty()
        self.particles.clear()
        self.spawn_timer, self.power_timer = .8, POWERUP_INTERVAL
        self.state = self.PLAYING

    def quit(self):
        pygame.event.post(pygame.event.Event(pygame.QUIT))

    def run(self):
        running = True
        while running:
            dt = min(self.clock.tick(FPS) / 1000, .04)
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        if self.state == self.PLAYING: self.state = self.PAUSED
                        elif self.state == self.PAUSED: self.state = self.PLAYING
                        elif self.state in (self.INSTRUCTIONS, self.HIGHSCORES, self.GAME_OVER): self.state = self.MENU
                    if event.key in (pygame.K_RETURN, pygame.K_SPACE):
                        if self.state == self.MENU: self.start_game()
                        elif self.state in (self.INSTRUCTIONS, self.HIGHSCORES): self.state = self.MENU
                        elif self.state == self.PAUSED: self.state = self.PLAYING
                        elif self.state == self.GAME_OVER: self.start_game()
                elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    self.handle_click(event.pos)
            if self.state == self.PLAYING:
                self.update_game(dt)
            self.draw()
            pygame.display.flip()
        pygame.quit()

    def handle_click(self, pos):
        if self.state == self.MENU:
            for i, (_, action) in enumerate(self.menu_items):
                if pygame.Rect(WIDTH//2-150, 300+i*58, 300, 48).collidepoint(pos): action(); break
        elif self.state == self.GAME_OVER and pygame.Rect(WIDTH//2-115, 420, 230, 52).collidepoint(pos):
            self.start_game()
        elif self.state == self.PAUSED:
            self.state = self.PLAYING

    def update_game(self, dt):
        keys = pygame.key.get_pressed()
        self.player.update(dt, keys)
        if keys[pygame.K_SPACE]:
            for bullet in self.player.shoot():
                self.bullets.add(bullet); self.sounds.play("shot")
        self.spawn_timer -= dt
        if self.spawn_timer <= 0:
            kind = random.choices(["scout", "weaver", "tank"], weights=[58, 30, 12])[0]
            self.enemies.add(Enemy(kind, self.wave))
            self.spawn_timer = max(.28, 1.05 - self.wave * .045) * random.uniform(.72, 1.18)
        self.power_timer -= dt
        if self.power_timer <= 0:
            self.powerups.add(PowerUp(random.randint(40, WIDTH-40), -20))
            self.power_timer = random.uniform(18, 25)
        self.enemies.update(dt); self.bullets.update(dt); self.enemy_bullets.update(dt); self.powerups.update(dt)
        for bullet in list(self.bullets):
            for enemy in list(self.enemies):
                if circle_collision(bullet, enemy):
                    bullet.kill()
                    if enemy.damage():
                        self.score += score_for_enemy(enemy.kind, self.wave); self.kills += 1
                        self.burst(enemy.rect.center, enemy.TYPES[enemy.kind][0]); self.sounds.play("boom")
                        if random.random() < .14: self.powerups.add(PowerUp(enemy.x, enemy.y))
                    break
        for enemy in list(self.enemies):
            if circle_collision(enemy, self.player):
                enemy.kill(); self.player.hit(35); self.burst(enemy.rect.center, PINK); self.sounds.play("hit")
            elif enemy.rect.top > HEIGHT:
                enemy.kill()
                self.player.hit(20)
        for power in list(self.powerups):
            if circle_collision(power, self.player):
                self.apply_power(power.kind); power.kill(); self.sounds.play("power")
        if self.kills >= self.wave * 10:
            self.wave += 1
        if self.player.health.current <= 0:
            self.player.lives -= 1
            if self.player.lives <= 0: self.end_game()
            else:
                self.player.health.current = self.player.health.maximum
                self.player.invulnerable = 2.2
                self.burst(self.player.rect.center, CYAN)
        self.stars.update(dt)
        for p in self.particles: p.update(dt)
        self.particles = [p for p in self.particles if p.life > 0]

    def apply_power(self, kind):
        if kind == "health": self.player.health.heal(35)
        elif kind == "rapid": self.player.rapid_timer = 8
        elif kind == "shield": self.player.shield_timer = 7
        elif kind == "life": self.player.lives = min(5, self.player.lives + 1)

    def burst(self, pos, color):
        self.particles.extend(Particle(*pos, color) for _ in range(18))

    def end_game(self):
        self.high_score = max(self.high_score, self.score)
        self.store.save(self.high_score)
        self.state = self.GAME_OVER

    def label(self, text, font, color, center):
        image = font.render(str(text), True, color)
        self.screen.blit(image, image.get_rect(center=center))

    def draw(self):
        self.screen.fill(BG)
        self.stars.draw(self.screen)
        if self.state == self.MENU: self.draw_menu()
        elif self.state == self.INSTRUCTIONS: self.draw_instructions()
        elif self.state == self.HIGHSCORES: self.draw_highscores()
        elif self.state in (self.PLAYING, self.PAUSED, self.GAME_OVER):
            self.draw_action()
            if self.state == self.PAUSED: self.overlay("PAUSED", "Press ESC or ENTER to resume")
            if self.state == self.GAME_OVER: self.draw_game_over()

    def draw_menu(self):
        self.label("✦", self.big, CYAN, (WIDTH//2, 98))
        self.label("SPACE GUARDIAN", self.big, WHITE, (WIDTH//2, 168))
        self.label("DEFEND THE GALAXY  •  SURVIVE THE WAVES", self.small, CYAN, (WIDTH//2, 213))
        for i, (text, _) in enumerate(self.menu_items):
            rect = pygame.Rect(WIDTH//2-150, 300+i*58, 300, 48)
            hover = rect.collidepoint(pygame.mouse.get_pos())
            pygame.draw.rect(self.screen, (18, 40, 70) if hover else (12, 23, 46), rect, border_radius=8)
            pygame.draw.rect(self.screen, CYAN if hover else (38, 78, 108), rect, 2, border_radius=8)
            self.label(text, self.font, WHITE if hover else CYAN, rect.center)
        self.label(f"PERSONAL BEST  {self.high_score:,}", self.small, GOLD, (WIDTH//2, 565))

    def draw_instructions(self):
        self.label("FLIGHT MANUAL", self.big, WHITE, (WIDTH//2, 130))
        lines = ["WASD or ARROW KEYS   Move your ship", "SPACE   Fire your blasters", "ESC   Pause / resume mission", "", "Collect glowing cores for health, rapid fire, shields and extra lives.", "Weavers sweep across the screen; tanks take several hits.", "Survive, collect points and reach the next wave."]
        for i, line in enumerate(lines): self.label(line, self.font if i < 3 else self.small, CYAN if i < 3 else MUTED, (WIDTH//2, 235+i*43))
        self.label("ENTER or ESC to return", self.small, GOLD, (WIDTH//2, 565))

    def draw_highscores(self):
        self.label("HIGH SCORES", self.big, WHITE, (WIDTH//2, 190))
        self.label(f"{self.high_score:,}", self.big, GOLD, (WIDTH//2, 310))
        self.label("Your best local mission score", self.font, MUTED, (WIDTH//2, 365))
        self.label("ENTER or ESC to return", self.small, CYAN, (WIDTH//2, 520))

    def draw_action(self):
        for sprite in self.powerups: self.screen.blit(sprite.image, sprite.rect)
        for sprite in self.bullets: self.screen.blit(sprite.image, sprite.rect)
        for sprite in self.enemy_bullets: self.screen.blit(sprite.image, sprite.rect)
        for sprite in self.enemies: self.screen.blit(sprite.image, sprite.rect)
        if self.player:
            if self.player.invulnerable <= 0 or int(self.player.invulnerable*12)%2:
                self.screen.blit(self.player.image, self.player.rect)
            if self.player.shield_timer: pygame.draw.circle(self.screen, CYAN, self.player.rect.center, 28, 2)
        for p in self.particles: p.draw(self.screen)
        pygame.draw.rect(self.screen, (9, 17, 38), (0, 0, WIDTH, 56))
        self.label(f"SCORE  {self.score:06d}", self.font, WHITE, (125, 28))
        self.label(f"WAVE  {self.wave}", self.font, CYAN, (WIDTH//2, 28))
        self.label("♥ " * self.player.lives, self.font, PINK, (WIDTH-95, 27))
        pygame.draw.rect(self.screen, (35, 48, 68), (25, HEIGHT-25, 180, 10), border_radius=5)
        pygame.draw.rect(self.screen, GREEN if self.player.health.current > 35 else PINK, (25, HEIGHT-25, 180*self.player.health.current/self.player.health.maximum, 10), border_radius=5)

    def overlay(self, title, subtitle):
        shade = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA); shade.fill((2, 5, 18, 190)); self.screen.blit(shade, (0, 0))
        self.label(title, self.big, WHITE, (WIDTH//2, HEIGHT//2-25))
        self.label(subtitle, self.font, CYAN, (WIDTH//2, HEIGHT//2+35))

    def draw_game_over(self):
        self.overlay("MISSION FAILED", f"Final score  {self.score:,}   •   Best  {self.high_score:,}")
        rect = pygame.Rect(WIDTH//2-115, 420, 230, 52)
        pygame.draw.rect(self.screen, (12, 38, 61), rect, border_radius=8); pygame.draw.rect(self.screen, CYAN, rect, 2, border_radius=8)
        self.label("RESTART", self.font, WHITE, rect.center)
        self.label("ENTER to restart  •  ESC for menu", self.small, MUTED, (WIDTH//2, 510))

