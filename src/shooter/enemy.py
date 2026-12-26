"""敵"""

import random

import pygame

from .image import load_image
from .settings import (
    ENEMY_AIMED_RATE,
    ENEMY_FIRE_DELAY,
    ENEMY_FIRE_INTERVAL,
    ENEMY_HEIGHT,
    ENEMY_SPEED,
    ENEMY_WIDTH,
)


class Enemy(pygame.sprite.Sprite):
    def __init__(self, bounds):
        super().__init__()
        self.image = load_image("enemy.png", (ENEMY_WIDTH, ENEMY_HEIGHT))
        x = random.randint(0, bounds.width - ENEMY_WIDTH)
        self.rect = self.image.get_rect(left=x, bottom=bounds.top)
        self.pos = pygame.Vector2(self.rect.center)
        self.bounds = bounds
        self.fire_timer = ENEMY_FIRE_DELAY
        self.aimed = random.random() < ENEMY_AIMED_RATE

    def update(self, dt):
        self.pos.y += ENEMY_SPEED * dt
        self.rect.center = self.pos
        if self.rect.top > self.bounds.bottom:
            self.kill()
        self.fire_timer -= dt

    def can_fire(self):
        return self.fire_timer <= 0

    def reload(self):
        self.fire_timer = ENEMY_FIRE_INTERVAL
