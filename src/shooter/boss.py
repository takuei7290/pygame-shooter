"""ボス"""

import pygame

from .image import load_image
from .settings import BOSS_HEIGHT, BOSS_SPEED, BOSS_STOP_Y, BOSS_WIDTH


class Boss(pygame.sprite.Sprite):
    def __init__(self, bounds):
        super().__init__()
        self.image = load_image("enemy.png", (BOSS_WIDTH, BOSS_HEIGHT))
        self.rect = self.image.get_rect(midbottom=bounds.midtop)  # 画面のすぐ上
        self.pos = pygame.Vector2(self.rect.center)

    def update(self, dt):
        self.pos.y += BOSS_SPEED * dt
        self.pos.y = min(self.pos.y, BOSS_STOP_Y)  # この高さより下には行かない
        self.rect.center = self.pos
