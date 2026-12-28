"""敵"""

import random

import pygame

from .image import load_flash_image, load_image
from .settings import (
    ENEMY_AIMED_RATE,
    ENEMY_FIRE_DELAY,
    ENEMY_FIRE_INTERVAL,
    ENEMY_FLASH_TIME,
    ENEMY_HEIGHT,
    ENEMY_HP,
    ENEMY_SPEED,
    ENEMY_WIDTH,
)


class Enemy(pygame.sprite.Sprite):
    def __init__(self, bounds):
        super().__init__()
        self.normal_image = load_image("enemy.png", (ENEMY_WIDTH, ENEMY_HEIGHT))
        self.flash_image = load_flash_image("enemy.png", (ENEMY_WIDTH, ENEMY_HEIGHT))
        self.image = self.normal_image
        x = random.randint(0, bounds.width - ENEMY_WIDTH)
        self.rect = self.image.get_rect(left=x, bottom=bounds.top)
        self.pos = pygame.Vector2(self.rect.center)
        self.bounds = bounds
        self.fire_timer = ENEMY_FIRE_DELAY
        self.aimed = random.random() < ENEMY_AIMED_RATE
        self.hp = ENEMY_HP
        self.flash_timer = 0

    def update(self, dt):
        self.pos.y += ENEMY_SPEED * dt
        self.rect.center = self.pos
        if self.rect.top > self.bounds.bottom:
            self.kill()
        self.fire_timer -= dt
        self.flash_timer -= dt
        if self.flash_timer > 0:
            self.image = self.flash_image
        else:
            self.image = self.normal_image

    def can_fire(self):
        return self.fire_timer <= 0

    def reload(self):
        self.fire_timer = ENEMY_FIRE_INTERVAL

    def damage(self, amount):
        self.hp -= amount
        self.flash_timer = ENEMY_FLASH_TIME
        if self.hp <= 0:
            self.kill()
            return True
        return False
