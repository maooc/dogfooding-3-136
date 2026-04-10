import pygame
import random
from enum import Enum

class GameState(Enum):
    START = 1
    PLAY = 2
    GAME_OVER = 3

class Player:
    def __init__(self, screen_width, screen_height):
        self.screen_width = screen_width
        self.screen_height = screen_height
        self.width = 50
        self.height = 40
        self.x = screen_width // 2 - self.width // 2
        self.y = screen_height - 80
        self.speed = 8
        self.color = (0, 200, 255)
        self.lives = 3
        self.invincible = False
        self.invincible_time = 0

    def move_left(self):
        self.x = max(0, self.x - self.speed)

    def move_right(self):
        self.x = min(self.screen_width - self.width, self.x + self.speed)

    def draw(self, screen):
        if self.invincible and pygame.time.get_ticks() % 200 < 100:
            return
        points = [
            (self.x + self.width // 2, self.y),
            (self.x, self.y + self.height),
            (self.x + self.width, self.y + self.height)
        ]
        pygame.draw.polygon(screen, self.color, points)
        pygame.draw.rect(screen, (255, 100, 0), 
                        (self.x + self.width // 2 - 5, self.y + self.height, 10, 15))

    def get_rect(self):
        return pygame.Rect(self.x, self.y, self.width, self.height)

    def hit(self):
        if not self.invincible:
            self.lives -= 1
            self.invincible = True
            self.invincible_time = pygame.time.get_ticks()

    def update(self):
        if self.invincible and pygame.time.get_ticks() - self.invincible_time > 2000:
            self.invincible = False

class Bullet:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.width = 4
        self.height = 15
        self.speed = 12
        self.color = (255, 255, 0)

    def update(self):
        self.y -= self.speed

    def draw(self, screen):
        pygame.draw.rect(screen, self.color, (self.x, self.y, self.width, self.height))

    def get_rect(self):
        return pygame.Rect(self.x, self.y, self.width, self.height)

    def is_off_screen(self, screen_height):
        return self.y < -self.height

class Enemy:
    def __init__(self, screen_width):
        self.screen_width = screen_width
        self.width = 40
        self.height = 35
        self.x = random.randint(0, screen_width - self.width)
        self.y = -self.height
        self.speed_y = random.uniform(1.5, 3)
        self.speed_x = random.choice([-1, 1]) * random.uniform(0.5, 2)
        self.color = (255, 50, 50)

    def update(self):
        self.y += self.speed_y
        self.x += self.speed_x
        if self.x <= 0 or self.x >= self.screen_width - self.width:
            self.speed_x *= -1

    def draw(self, screen):
        points = [
            (self.x, self.y),
            (self.x + self.width, self.y),
            (self.x + self.width // 2, self.y + self.height)
        ]
        pygame.draw.polygon(screen, self.color, points)

    def get_rect(self):
        return pygame.Rect(self.x, self.y, self.width, self.height)

    def is_off_screen(self, screen_height):
        return self.y > screen_height

class SpriteGroup:
    def __init__(self):
        self.sprites = []

    def add(self, sprite):
        self.sprites.append(sprite)

    def remove(self, sprite):
        self.sprites.remove(sprite)

    def update(self):
        for sprite in self.sprites:
            sprite.update()

    def draw(self, screen):
        for sprite in self.sprites:
            sprite.draw(screen)

    def __iter__(self):
        return iter(self.sprites[:])

    def __len__(self):
        return len(self.sprites)

class Game:
    def __init__(self):
        pygame.init()
        self.screen_width = 800
        self.screen_height = 600
        self.screen = pygame.display.set_mode((self.screen_width, self.screen_height))
        pygame.display.set_caption("太空射击")
        self.clock = pygame.time.Clock()
        self.font_large = pygame.font.Font(None, 72)
        self.font_medium = pygame.font.Font(None, 48)
        self.font_small = pygame.font.Font(None, 36)
        
        self.state = GameState.START
        self.score = 0
        self.last_spawn_time = 0
        self.spawn_interval = 1000
        
        self.player = None
        self.bullets = None
        self.enemies = None
        
        self.reset_game()

    def reset_game(self):
        self.player = Player(self.screen_width, self.screen_height)
        self.bullets = SpriteGroup()
        self.enemies = SpriteGroup()
        self.score = 0
        self.last_spawn_time = 0

    def spawn_enemies(self):
        current_time = pygame.time.get_ticks()
        if current_time - self.last_spawn_time >= self.spawn_interval:
            count = random.randint(3, 5)
            for _ in range(count):
                self.enemies.add(Enemy(self.screen_width))
            self.last_spawn_time = current_time

    def check_collisions(self):
        for bullet in self.bullets:
            for enemy in self.enemies:
                if bullet.get_rect().colliderect(enemy.get_rect()):
                    self.bullets.remove(bullet)
                    self.enemies.remove(enemy)
                    self.score += 10
                    break

        for enemy in self.enemies:
            if enemy.get_rect().colliderect(self.player.get_rect()):
                self.enemies.remove(enemy)
                self.player.hit()
                if self.player.lives <= 0:
                    self.state = GameState.GAME_OVER
                break

    def cleanup_sprites(self):
        for bullet in self.bullets:
            if bullet.is_off_screen(self.screen_height):
                self.bullets.remove(bullet)
        
        for enemy in self.enemies:
            if enemy.is_off_screen(self.screen_height):
                self.enemies.remove(enemy)

    def handle_input(self):
        keys = pygame.key.get_pressed()
        
        if self.state == GameState.PLAY:
            if keys[pygame.K_LEFT]:
                self.player.move_left()
            if keys[pygame.K_RIGHT]:
                self.player.move_right()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False
            
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_SPACE:
                    if self.state == GameState.START:
                        self.state = GameState.PLAY
                    elif self.state == GameState.PLAY:
                        bullet_x = self.player.x + self.player.width // 2 - 2
                        bullet_y = self.player.y
                        self.bullets.add(Bullet(bullet_x, bullet_y))
                
                if event.key == pygame.K_r and self.state == GameState.GAME_OVER:
                    self.reset_game()
                    self.state = GameState.PLAY
                
                if event.key == pygame.K_ESCAPE:
                    return False
        
        return True

    def draw_start_screen(self):
        title = self.font_large.render("太空射击", True, (0, 255, 255))
        start_text = self.font_medium.render("按空格键开始", True, (255, 255, 255))
        
        title_rect = title.get_rect(center=(self.screen_width//2, self.screen_height//2 - 50))
        start_rect = start_text.get_rect(center=(self.screen_width//2, self.screen_height//2 + 50))
        
        self.screen.blit(title, title_rect)
        self.screen.blit(start_text, start_rect)

    def draw_game_over_screen(self):
        game_over = self.font_large.render("游戏结束", True, (255, 50, 50))
        score_text = self.font_medium.render(f"最终得分: {self.score}", True, (255, 255, 255))
        restart_text = self.font_small.render("按 R 键重新开始", True, (200, 200, 200))
        
        go_rect = game_over.get_rect(center=(self.screen_width//2, self.screen_height//2 - 60))
        score_rect = score_text.get_rect(center=(self.screen_width//2, self.screen_height//2 + 10))
        restart_rect = restart_text.get_rect(center=(self.screen_width//2, self.screen_height//2 + 70))
        
        self.screen.blit(game_over, go_rect)
        self.screen.blit(score_text, score_rect)
        self.screen.blit(restart_text, restart_rect)

    def draw_hud(self):
        score_text = self.font_small.render(f"分数: {self.score}", True, (255, 255, 255))
        lives_text = self.font_small.render(f"生命: {self.player.lives}", True, (255, 50, 50))
        
        self.screen.blit(score_text, (20, 20))
        self.screen.blit(lives_text, (20, 60))

    def run(self):
        running = True
        while running:
            self.screen.fill((20, 20, 40))
            
            running = self.handle_input()
            
            if self.state == GameState.PLAY:
                self.spawn_enemies()
                self.player.update()
                self.bullets.update()
                self.enemies.update()
                self.check_collisions()
                self.cleanup_sprites()
                
                self.player.draw(self.screen)
                self.bullets.draw(self.screen)
                self.enemies.draw(self.screen)
                self.draw_hud()
            
            elif self.state == GameState.START:
                self.draw_start_screen()
            
            elif self.state == GameState.GAME_OVER:
                self.draw_game_over_screen()
            
            pygame.display.flip()
            self.clock.tick(60)
        
        pygame.quit()

if __name__ == "__main__":
    game = Game()
    game.run()
