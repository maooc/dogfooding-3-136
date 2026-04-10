import pygame
import random
import math
from enum import Enum

pygame.init()

SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600
FPS = 60

WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
RED = (255, 0, 0)
GREEN = (0, 255, 0)
BLUE = (0, 100, 255)
YELLOW = (255, 255, 0)
CYAN = (0, 255, 255)
ORANGE = (255, 165, 0)

class GameState(Enum):
    START = 1
    PLAY = 2
    GAME_OVER = 3

class SpriteGroup:
    def __init__(self):
        self._sprites = []
        
    def add(self, *sprites):
        for sprite in sprites:
            if sprite not in self._sprites:
                self._sprites.append(sprite)
                sprite._add_group(self)
                
    def remove(self, sprite):
        if sprite in self._sprites:
            self._sprites.remove(sprite)
            
    def update(self, *args):
        for sprite in self._sprites[:]:
            sprite.update(*args)
        self._cleanup_dead()
            
    def draw(self, surface):
        for sprite in self._sprites:
            surface.blit(sprite.image, sprite.rect)
            
    def _cleanup_dead(self):
        self._sprites = [s for s in self._sprites if s.alive]
            
    def __len__(self):
        return len(self._sprites)
    
    def __iter__(self):
        return iter(self._sprites[:])
    
    def __contains__(self, sprite):
        return sprite in self._sprites
    
    def empty(self):
        for sprite in self._sprites[:]:
            sprite.alive = False
        self._sprites.clear()
        
    def sprites(self):
        return self._sprites[:]
    
    def has(self, sprite):
        return sprite in self._sprites
    
    def groupcollide(self, group2):
        collisions = {}
        for sprite1 in self._sprites:
            if not sprite1.alive:
                continue
            hit_list = []
            for sprite2 in group2._sprites:
                if sprite2.alive and sprite1.rect.colliderect(sprite2.rect):
                    hit_list.append(sprite2)
            if hit_list:
                collisions[sprite1] = hit_list
        return collisions
    
    def spritecollide(self, sprite):
        hit_list = []
        if not sprite.alive:
            return hit_list
        for other in self._sprites:
            if other.alive and sprite.rect.colliderect(other.rect):
                hit_list.append(other)
        return hit_list


class BaseSprite:
    def __init__(self):
        self.alive = True
        self._groups = []
        self.image = None
        self.rect = None
        
    def _add_group(self, group):
        if group not in self._groups:
            self._groups.append(group)
            
    def kill(self):
        self.alive = False
        for group in self._groups:
            group.remove(self)
        self._groups.clear()

class Player(BaseSprite):
    def __init__(self):
        super().__init__()
        self.width = 50
        self.height = 40
        self.image = self._create_ship_image()
        self.rect = self.image.get_rect()
        self.rect.centerx = SCREEN_WIDTH // 2
        self.rect.bottom = SCREEN_HEIGHT - 10
        self.speed = 5
        self.lives = 3
        
    def _create_ship_image(self):
        surface = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
        points = [
            (self.width // 2, 0),
            (self.width, self.height),
            (self.width // 2, self.height - 10),
            (0, self.height)
        ]
        pygame.draw.polygon(surface, CYAN, points)
        pygame.draw.polygon(surface, WHITE, points, 2)
        pygame.draw.circle(surface, BLUE, (self.width // 2, self.height // 2), 5)
        return surface
    
    def update(self):
        keys = pygame.key.get_pressed()
        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            self.rect.x -= self.speed
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            self.rect.x += self.speed
            
        if self.rect.left < 0:
            self.rect.left = 0
        if self.rect.right > SCREEN_WIDTH:
            self.rect.right = SCREEN_WIDTH
    
    def draw_lives(self, screen):
        try:
            font_cn = pygame.font.SysFont('pingfang', 36)
        except:
            font_cn = pygame.font.Font(None, 36)
        lives_text = font_cn.render(f"生命: {self.lives}", True, WHITE)
        screen.blit(lives_text, (10, 10))

class Bullet(BaseSprite):
    def __init__(self, x, y):
        super().__init__()
        self.width = 6
        self.height = 15
        self.image = self._create_bullet_image()
        self.rect = self.image.get_rect()
        self.rect.centerx = x
        self.rect.bottom = y
        self.speed = 8
        
    def _create_bullet_image(self):
        surface = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
        pygame.draw.rect(surface, YELLOW, (0, 0, self.width, self.height), border_radius=3)
        pygame.draw.rect(surface, WHITE, (0, 0, self.width, self.height), 1, border_radius=3)
        return surface
    
    def update(self):
        self.rect.y -= self.speed
        if self.rect.bottom < 0:
            self.kill()

class Enemy(BaseSprite):
    def __init__(self):
        super().__init__()
        self.width = 40
        self.height = 35
        self.image = self._create_enemy_image()
        self.rect = self.image.get_rect()
        self.rect.x = random.randint(0, SCREEN_WIDTH - self.width)
        self.rect.y = random.randint(-100, -40)
        self.speed_y = random.uniform(1.5, 3.0)
        self.speed_x = random.choice([-1, 0, 1]) * random.uniform(0.5, 1.5)
        self.direction_change_timer = 0
        
    def _create_enemy_image(self):
        surface = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
        points = [
            (self.width // 2, self.height),
            (0, 0),
            (self.width // 4, 5),
            (self.width * 3 // 4, 5),
            (self.width, 0)
        ]
        pygame.draw.polygon(surface, RED, points)
        pygame.draw.polygon(surface, ORANGE, points, 2)
        pygame.draw.circle(surface, YELLOW, (self.width // 2, self.height // 3), 4)
        return surface
    
    def update(self):
        self.rect.y += self.speed_y
        self.rect.x += self.speed_x
        
        self.direction_change_timer += 1
        if self.direction_change_timer > 60:
            self.direction_change_timer = 0
            if random.random() < 0.3:
                self.speed_x = random.choice([-1, 0, 1]) * random.uniform(0.5, 1.5)
        
        if self.rect.left < 0:
            self.rect.left = 0
            self.speed_x = abs(self.speed_x)
        if self.rect.right > SCREEN_WIDTH:
            self.rect.right = SCREEN_WIDTH
            self.speed_x = -abs(self.speed_x)
            
        if self.rect.top > SCREEN_HEIGHT:
            self.kill()

class Star:
    def __init__(self):
        self.x = random.randint(0, SCREEN_WIDTH)
        self.y = random.randint(0, SCREEN_HEIGHT)
        self.speed = random.uniform(0.5, 2.0)
        self.size = int(self.speed)
        self.brightness = int(100 + self.speed * 50)
        
    def update(self):
        self.y += self.speed
        if self.y > SCREEN_HEIGHT:
            self.y = 0
            self.x = random.randint(0, SCREEN_WIDTH)
            
    def draw(self, screen):
        color = (self.brightness, self.brightness, self.brightness)
        pygame.draw.circle(screen, color, (int(self.x), int(self.y)), self.size)

class Game:
    def __init__(self):
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("Space Shooter")
        self.clock = pygame.time.Clock()
        self.font_large = pygame.font.Font(None, 72)
        self.font_medium = pygame.font.Font(None, 48)
        self.font_small = pygame.font.Font(None, 36)
        
        self.reset_game()
        self.stars = [Star() for _ in range(100)]
        
    def reset_game(self):
        self.player = Player()
        self.bullets = SpriteGroup()
        self.enemies = SpriteGroup()
        self.all_sprites = SpriteGroup()
        self.all_sprites.add(self.player)
        
        self.score = 0
        self.state = GameState.START
        self.enemy_spawn_timer = 0
        self.shoot_cooldown = 0
        
    def spawn_enemies(self):
        num_enemies = random.randint(3, 5)
        for _ in range(num_enemies):
            enemy = Enemy()
            self.enemies.add(enemy)
            self.all_sprites.add(enemy)
    
    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False
            
            if event.type == pygame.KEYDOWN:
                if self.state == GameState.START:
                    if event.key == pygame.K_SPACE:
                        self.state = GameState.PLAY
                        
                elif self.state == GameState.PLAY:
                    if event.key == pygame.K_SPACE:
                        self.shoot()
                        
                elif self.state == GameState.GAME_OVER:
                    if event.key == pygame.K_r:
                        self.reset_game()
                        self.state = GameState.PLAY
        
        return True
    
    def shoot(self):
        if self.shoot_cooldown <= 0:
            bullet = Bullet(self.player.rect.centerx, self.player.rect.top)
            self.bullets.add(bullet)
            self.all_sprites.add(bullet)
            self.shoot_cooldown = 15
    
    def update(self):
        for star in self.stars:
            star.update()
            
        if self.state != GameState.PLAY:
            return
            
        self.all_sprites.update()
        
        if self.shoot_cooldown > 0:
            self.shoot_cooldown -= 1
        
        self.enemy_spawn_timer += 1
        if self.enemy_spawn_timer >= 60:
            self.enemy_spawn_timer = 0
            self.spawn_enemies()
        
        bullet_enemy_hits = self.bullets.groupcollide(self.enemies)
        for bullet, enemies in bullet_enemy_hits.items():
            bullet.kill()
            for enemy in enemies:
                enemy.kill()
            self.score += len(enemies) * 10
        
        enemy_player_hits = self.enemies.spritecollide(self.player)
        for enemy in enemy_player_hits:
            enemy.kill()
        if enemy_player_hits:
            self.player.lives -= 1
            if self.player.lives <= 0:
                self.state = GameState.GAME_OVER
    
    def draw_start_screen(self):
        title = self.font_large.render("SPACE SHOOTER", True, CYAN)
        title_rect = title.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 3))
        self.screen.blit(title, title_rect)
        
        try:
            font_cn = pygame.font.SysFont('pingfang', 36)
        except:
            font_cn = pygame.font.Font(None, 36)
        
        subtitle = font_cn.render("按空格开始", True, WHITE)
        subtitle_rect = subtitle.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2))
        self.screen.blit(subtitle, subtitle_rect)
        
        instructions = [
            "操作说明:",
            "方向键 / A,D - 移动",
            "空格 - 发射"
        ]
        y_offset = SCREEN_HEIGHT * 2 // 3
        for line in instructions:
            text = font_cn.render(line, True, YELLOW)
            text_rect = text.get_rect(center=(SCREEN_WIDTH // 2, y_offset))
            self.screen.blit(text, text_rect)
            y_offset += 30
    
    def draw_game_over_screen(self):
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 128))
        self.screen.blit(overlay, (0, 0))
        
        game_over_text = self.font_large.render("GAME OVER", True, RED)
        game_over_rect = game_over_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 3))
        self.screen.blit(game_over_text, game_over_rect)
        
        try:
            font_cn = pygame.font.SysFont('pingfang', 36)
        except:
            font_cn = pygame.font.Font(None, 36)
        
        score_text = font_cn.render(f"最终得分: {self.score}", True, WHITE)
        score_rect = score_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2))
        self.screen.blit(score_text, score_rect)
        
        restart_text = font_cn.render("按 R 重开", True, YELLOW)
        restart_rect = restart_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT * 2 // 3))
        self.screen.blit(restart_text, restart_rect)
    
    def draw_hud(self):
        try:
            font_cn = pygame.font.SysFont('pingfang', 36)
        except:
            font_cn = pygame.font.Font(None, 36)
        score_text = font_cn.render(f"得分: {self.score}", True, WHITE)
        self.screen.blit(score_text, (SCREEN_WIDTH - 150, 10))
        
        self.player.draw_lives(self.screen)
    
    def draw(self):
        self.screen.fill(BLACK)
        
        for star in self.stars:
            star.draw(self.screen)
        
        if self.state == GameState.START:
            self.draw_start_screen()
        elif self.state == GameState.PLAY:
            self.all_sprites.draw(self.screen)
            self.draw_hud()
        elif self.state == GameState.GAME_OVER:
            self.all_sprites.draw(self.screen)
            self.draw_hud()
            self.draw_game_over_screen()
        
        pygame.display.flip()
    
    def run(self):
        running = True
        while running:
            running = self.handle_events()
            self.update()
            self.draw()
            self.clock.tick(FPS)
        
        pygame.quit()

if __name__ == "__main__":
    game = Game()
    game.run()
