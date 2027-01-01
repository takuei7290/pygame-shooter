"""ボス"""

import pygame

from .image import load_flash_image, load_image
from .settings import (
    BOSS_HEIGHT,
    BOSS_HP,
    BOSS_SPEED,
    BOSS_STOP_Y,
    BOSS_WIDTH,
    ENEMY_FLASH_TIME,
)


class Boss(pygame.sprite.Sprite):
    def __init__(self, bounds):
        super().__init__()
        self.normal_image = load_image("enemy.png", (BOSS_WIDTH, BOSS_HEIGHT))
        self.flash_image = load_flash_image("enemy.png", (BOSS_WIDTH, BOSS_HEIGHT))
        self.image = self.normal_image  # 最初はどっちの絵？
        self.rect = self.image.get_rect(midbottom=bounds.midtop)  # 画面のすぐ上
        self.pos = pygame.Vector2(self.rect.center)
        self.hp = BOSS_HP
        self.flash_timer = 0

    def update(self, dt):
        self.pos.y += BOSS_SPEED * dt
        self.pos.y = min(self.pos.y, BOSS_STOP_Y)  # この高さより下には行かない
        self.rect.center = self.pos
        self.flash_timer -= dt
        if self.flash_timer > 0:
            self.image = self.flash_image
        else:
            self.image = self.normal_image

    def damage(self, amount):
        self.hp -= amount
        self.flash_timer = ENEMY_FLASH_TIME
        if self.hp <= 0:
            self.kill()
            return True  # 倒れた
        return False  # まだ倒れていない
