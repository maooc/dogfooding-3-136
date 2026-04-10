import pygame
import random
import math

# 初始化 Pygame
pygame.init()

# 屏幕设置
SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600
FPS = 60

# 颜色定义
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
RED = (255, 0, 0)
GREEN = (0, 255, 0)
BLUE = (0, 100, 255)
YELLOW = (255, 255, 0)
ORANGE = (255, 165, 0)
PURPLE = (147, 0, 211)
CYAN = (0, 255, 255)
GRAY = (128, 128, 128)
DARK_GRAY = (64, 64, 64)

# 游戏状态
STATE_START = 0
STATE_PLAY = 1
STATE_GAME_OVER = 2


def create_player_surface():
    """创建玩家飞船表面"""
    surface = pygame.Surface((40, 50), pygame.SRCALPHA)
    # 飞船主体
    pygame.draw.polygon(surface, BLUE, [(20, 0), (0, 40), (20, 30), (40, 40)])
    # 飞船细节
    pygame.draw.polygon(surface, CYAN, [(20, 5), (5, 35), (20, 28), (35, 35)])
    # 引擎火焰
    pygame.draw.polygon(surface, ORANGE, [(15, 42), (20, 50), (25, 42)])
    return surface


def create_enemy_surface():
    """创建敌人飞船表面"""
    surface = pygame.Surface((35, 35), pygame.SRCALPHA)
    # 敌人主体（倒三角形）
    pygame.draw.polygon(surface, RED, [(17, 35), (0, 0), (35, 0)])
    # 敌人细节
    pygame.draw.polygon(surface, ORANGE, [(17, 30), (5, 5), (30, 5)])
    # 眼睛
    pygame.draw.circle(surface, YELLOW, (12, 12), 4)
    pygame.draw.circle(surface, YELLOW, (23, 12), 4)
    pygame.draw.circle(surface, BLACK, (12, 12), 2)
    pygame.draw.circle(surface, BLACK, (23, 12), 2)
    return surface


def create_bullet_surface():
    """创建子弹表面"""
    surface = pygame.Surface((6, 15), pygame.SRCALPHA)
    pygame.draw.rect(surface, YELLOW, (0, 0, 6, 15), border_radius=3)
    pygame.draw.rect(surface, WHITE, (1, 1, 4, 8), border_radius=2)
    return surface


def create_star_surface(size):
    """创建星星表面"""
    surface = pygame.Surface((size * 2, size * 2), pygame.SRCALPHA)
    pygame.draw.circle(surface, WHITE, (size, size), size)
    return surface


class Bullet(pygame.sprite.Sprite):
    """子弹类"""
    def __init__(self, x, y):
        super().__init__()
        self.image = create_bullet_surface()
        self.rect = self.image.get_rect()
        self.rect.centerx = x
        self.rect.bottom = y
        self.speed = 8

    def update(self):
        self.rect.y -= self.speed
        if self.rect.bottom < 0:
            self.kill()


class Player(pygame.sprite.Sprite):
    """玩家类"""
    def __init__(self):
        super().__init__()
        self.image = create_player_surface()
        self.rect = self.image.get_rect()
        self.rect.centerx = SCREEN_WIDTH // 2
        self.rect.bottom = SCREEN_HEIGHT - 20
        self.speed = 6
        self.shoot_delay = 250  # 射击冷却时间（毫秒）
        self.last_shot = 0

    def update(self):
        # 获取按键状态
        keys = pygame.key.get_pressed()
        
        # 左右移动
        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            self.rect.x -= self.speed
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            self.rect.x += self.speed
        
        # 限制在屏幕内
        if self.rect.left < 0:
            self.rect.left = 0
        if self.rect.right > SCREEN_WIDTH:
            self.rect.right = SCREEN_WIDTH

    def shoot(self):
        """发射子弹"""
        now = pygame.time.get_ticks()
        if now - self.last_shot > self.shoot_delay:
            self.last_shot = now
            bullet = Bullet(self.rect.centerx, self.rect.top)
            return bullet
        return None


class Enemy(pygame.sprite.Sprite):
    """敌人类"""
    def __init__(self):
        super().__init__()
        self.image = create_enemy_surface()
        self.rect = self.image.get_rect()
        self.rect.x = random.randint(0, SCREEN_WIDTH - self.rect.width)
        self.rect.y = -self.rect.height
        self.speed_y = random.uniform(1.5, 3.0)
        self.speed_x = random.uniform(-1.0, 1.0)
        self.drift_change_timer = 0
        self.drift_change_interval = random.randint(30, 90)  # 帧数

    def update(self):
        # 向下移动
        self.rect.y += self.speed_y
        
        # 左右漂移
        self.rect.x += self.speed_x
        
        # 定期改变漂移方向
        self.drift_change_timer += 1
        if self.drift_change_timer >= self.drift_change_interval:
            self.drift_change_timer = 0
            self.speed_x = random.uniform(-1.5, 1.5)
            self.drift_change_interval = random.randint(30, 90)
        
        # 保持在屏幕边界内（左右反弹）
        if self.rect.left < 0:
            self.rect.left = 0
            self.speed_x = abs(self.speed_x)
        if self.rect.right > SCREEN_WIDTH:
            self.rect.right = SCREEN_WIDTH
            self.speed_x = -abs(self.speed_x)
        
        # 移出屏幕底部则删除
        if self.rect.top > SCREEN_HEIGHT:
            self.kill()


class Star(pygame.sprite.Sprite):
    """背景星星类"""
    def __init__(self):
        super().__init__()
        self.size = random.randint(1, 3)
        self.image = create_star_surface(self.size)
        self.rect = self.image.get_rect()
        self.rect.x = random.randint(0, SCREEN_WIDTH)
        self.rect.y = random.randint(0, SCREEN_HEIGHT)
        self.speed = random.uniform(0.5, 2.0)
        self.twinkle = random.randint(0, 100)

    def update(self):
        self.rect.y += self.speed
        if self.rect.top > SCREEN_HEIGHT:
            self.rect.y = -self.size
            self.rect.x = random.randint(0, SCREEN_WIDTH)


class Particle(pygame.sprite.Sprite):
    """粒子效果类"""
    def __init__(self, x, y, color):
        super().__init__()
        self.size = random.randint(3, 8)
        self.image = pygame.Surface((self.size * 2, self.size * 2), pygame.SRCALPHA)
        pygame.draw.circle(self.image, color, (self.size, self.size), self.size)
        self.rect = self.image.get_rect()
        self.rect.center = (x, y)
        self.speed_x = random.uniform(-3, 3)
        self.speed_y = random.uniform(-3, 3)
        self.life = 30
        self.alpha = 255

    def update(self):
        self.rect.x += self.speed_x
        self.rect.y += self.speed_y
        self.life -= 1
        self.alpha -= 8
        if self.alpha < 0:
            self.alpha = 0
        self.image.set_alpha(self.alpha)
        if self.life <= 0:
            self.kill()


class SpriteGroup:
    """精灵组管理类 - 统一管理多个精灵组"""
    def __init__(self):
        self.groups = {}

    def add_group(self, name, group):
        """添加一个精灵组"""
        self.groups[name] = group

    def get(self, name):
        """获取指定名称的精灵组"""
        return self.groups.get(name)

    def add_to(self, name, sprite):
        """向指定组添加精灵"""
        if name in self.groups:
            self.groups[name].add(sprite)

    def remove_from(self, name, sprite):
        """从指定组移除精灵"""
        if name in self.groups:
            self.groups[name].remove(sprite)

    def update(self, name=None):
        """更新精灵组，如果指定名称则只更新该组，否则更新所有组"""
        if name:
            if name in self.groups:
                self.groups[name].update()
        else:
            for group in self.groups.values():
                group.update()

    def draw(self, surface, name=None):
        """绘制精灵组，如果指定名称则只绘制该组，否则绘制所有组"""
        if name:
            if name in self.groups:
                self.groups[name].draw(surface)
        else:
            for group in self.groups.values():
                group.draw(surface)

    def clear(self, name=None):
        """清空精灵组，如果指定名称则只清空该组，否则清空所有组"""
        if name:
            if name in self.groups:
                self.groups[name].empty()
        else:
            for group in self.groups.values():
                group.empty()

    def check_collision(self, group1_name, group2_name, dokill1=False, dokill2=False):
        """检测两个精灵组之间的碰撞"""
        if group1_name in self.groups and group2_name in self.groups:
            return pygame.sprite.groupcollide(
                self.groups[group1_name],
                self.groups[group2_name],
                dokill1,
                dokill2
            )
        return {}

    def check_single_collision(self, sprite, group_name, dokill=False):
        """检测单个精灵与精灵组的碰撞"""
        if group_name in self.groups:
            return pygame.sprite.spritecollide(sprite, self.groups[group_name], dokill)
        return []


class Game:
    """游戏主类"""
    def __init__(self):
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("太空射击游戏")
        self.clock = pygame.time.Clock()
        self.running = True

        # 字体
        self.font_large = pygame.font.Font(None, 74)
        self.font_medium = pygame.font.Font(None, 48)
        self.font_small = pygame.font.Font(None, 36)

        # 游戏状态
        self.state = STATE_START
        self.score = 0
        self.lives = 3

        # 使用 SpriteGroup 管理精灵组
        self.sprite_group = SpriteGroup()
        self.sprite_group.add_group("all", pygame.sprite.Group())
        self.sprite_group.add_group("bullets", pygame.sprite.Group())
        self.sprite_group.add_group("enemies", pygame.sprite.Group())
        self.sprite_group.add_group("stars", pygame.sprite.Group())
        self.sprite_group.add_group("particles", pygame.sprite.Group())

        # 玩家
        self.player = Player()

        # 敌人生成计时器
        self.enemy_spawn_timer = 0
        self.enemy_spawn_interval = 1000  # 毫秒
        self.last_spawn_time = 0

        # 初始化背景星星
        self._init_stars()

    def _init_stars(self):
        """初始化背景星星"""
        for _ in range(50):
            star = Star()
            self.sprite_group.add_to("stars", star)
            self.sprite_group.add_to("all", star)

    def spawn_enemies(self):
        """生成敌人"""
        now = pygame.time.get_ticks()
        if now - self.last_spawn_time > self.enemy_spawn_interval:
            self.last_spawn_time = now
            num_enemies = random.randint(3, 5)
            for _ in range(num_enemies):
                enemy = Enemy()
                self.sprite_group.add_to("enemies", enemy)
                self.sprite_group.add_to("all", enemy)

    def create_explosion(self, x, y, color, count=10):
        """创建爆炸粒子效果"""
        for _ in range(count):
            particle = Particle(x, y, color)
            self.sprite_group.add_to("particles", particle)
            self.sprite_group.add_to("all", particle)

    def reset_game(self):
        """重置游戏"""
        self.score = 0
        self.lives = 3
        self.sprite_group.clear("all")
        self.sprite_group.clear("bullets")
        self.sprite_group.clear("enemies")
        self.sprite_group.clear("particles")

        # 重新添加星星
        self._init_stars()

        # 重新创建玩家
        self.player = Player()
        self.sprite_group.add_to("all", self.player)

        self.last_spawn_time = pygame.time.get_ticks()

    def handle_events(self):
        """处理事件"""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
            
            if event.type == pygame.KEYDOWN:
                if self.state == STATE_START:
                    if event.key == pygame.K_SPACE:
                        self.state = STATE_PLAY
                        self.reset_game()
                
                elif self.state == STATE_PLAY:
                    if event.key == pygame.K_SPACE:
                        bullet = self.player.shoot()
                        if bullet:
                            self.sprite_group.add_to("bullets", bullet)
                            self.sprite_group.add_to("all", bullet)
                
                elif self.state == STATE_GAME_OVER:
                    if event.key == pygame.K_r:
                        self.state = STATE_PLAY
                        self.reset_game()

    def update(self):
        """更新游戏逻辑"""
        if self.state == STATE_PLAY:
            # 更新所有精灵
            self.sprite_group.update("all")
            self.player.update()

            # 生成敌人
            self.spawn_enemies()

            # 碰撞检测 - 子弹击中敌人
            hits = self.sprite_group.check_collision("enemies", "bullets", True, True)
            for enemy in hits:
                self.score += 10
                self.create_explosion(enemy.rect.centerx, enemy.rect.centery, ORANGE, 15)

            # 碰撞检测 - 敌人碰到玩家
            if self.sprite_group.check_single_collision(self.player, "enemies", True):
                self.lives -= 1
                self.create_explosion(self.player.rect.centerx, self.player.rect.centery, RED, 20)
                if self.lives <= 0:
                    self.state = STATE_GAME_OVER

            # 更新星星（让它们继续动）
            self.sprite_group.update("stars")

    def draw(self):
        """绘制游戏画面"""
        # 绘制背景
        self.screen.fill(BLACK)
        
        if self.state == STATE_START:
            self._draw_start_screen()
        
        elif self.state == STATE_PLAY:
            # 绘制星星
            self.sprite_group.draw(self.screen, "stars")

            # 绘制所有精灵
            self.sprite_group.draw(self.screen, "all")
            self.screen.blit(self.player.image, self.player.rect)
            
            # 绘制 UI
            self._draw_ui()
        
        elif self.state == STATE_GAME_OVER:
            self._draw_game_over_screen()
        
        pygame.display.flip()

    def _draw_ui(self):
        """绘制游戏界面 UI"""
        # 分数
        score_text = self.font_small.render(f"分数: {self.score}", True, WHITE)
        self.screen.blit(score_text, (10, 10))
        
        # 生命值
        lives_text = self.font_small.render(f"生命: {self.lives}", True, WHITE)
        self.screen.blit(lives_text, (10, 50))
        
        # 绘制生命图标
        for i in range(self.lives):
            pygame.draw.polygon(self.screen, BLUE, [
                (SCREEN_WIDTH - 30 - i * 35, 15),
                (SCREEN_WIDTH - 45 - i * 35, 45),
                (SCREEN_WIDTH - 30 - i * 35, 40),
                (SCREEN_WIDTH - 15 - i * 35, 45)
            ])

    def _draw_start_screen(self):
        """绘制开始界面"""
        # 绘制星星背景
        self.sprite_group.update("stars")
        self.sprite_group.draw(self.screen, "stars")

        # 标题
        title = self.font_large.render("太空射击", True, CYAN)
        title_rect = title.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 3))
        self.screen.blit(title, title_rect)

        # 副标题
        subtitle = self.font_medium.render("SPACE SHOOTER", True, BLUE)
        subtitle_rect = subtitle.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 3 + 60))
        self.screen.blit(subtitle, subtitle_rect)

        # 提示文字
        hint = self.font_small.render("按空格开始", True, YELLOW)
        hint_rect = hint.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT * 2 // 3))
        self.screen.blit(hint, hint_rect)

        # 操作说明
        controls = self.font_small.render("← → 移动 | 空格 射击", True, GRAY)
        controls_rect = controls.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT * 2 // 3 + 50))
        self.screen.blit(controls, controls_rect)

    def _draw_game_over_screen(self):
        """绘制游戏结束界面"""
        # 绘制星星背景
        self.sprite_group.update("stars")
        self.sprite_group.draw(self.screen, "stars")

        # 游戏结束标题
        title = self.font_large.render("游戏结束", True, RED)
        title_rect = title.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 3))
        self.screen.blit(title, title_rect)

        # 最终得分
        score = self.font_medium.render(f"最终得分: {self.score}", True, WHITE)
        score_rect = score.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2))
        self.screen.blit(score, score_rect)

        # 重开提示
        hint = self.font_small.render("按 R 重开", True, YELLOW)
        hint_rect = hint.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT * 2 // 3))
        self.screen.blit(hint, hint_rect)

    def run(self):
        """游戏主循环"""
        while self.running:
            self.handle_events()
            self.update()
            self.draw()
            self.clock.tick(FPS)
        
        pygame.quit()


if __name__ == "__main__":
    game = Game()
    game.run()
