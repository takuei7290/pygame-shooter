"""敵の弾"""

import pygame

from .image import load_image
from .settings import ENEMY_BULLET_HEIGHT, ENEMY_BULLET_WIDTH


class EnemyBullet(pygame.sprite.Sprite):
    def __init__(self, pos, velocity, bounds):
        super().__init__()
        self.image = load_image(
            "enemy_bullet.png", (ENEMY_BULLET_WIDTH, ENEMY_BULLET_HEIGHT)
        )
        self.rect = self.image.get_rect(center=pos)
        self.pos = pygame.Vector2(self.rect.center)
        self.velocity = pygame.Vector2(velocity)
        self.bounds = bounds

    def update(self, dt):
        self.pos += self.velocity * dt
        self.rect.center = self.pos
        if not self.rect.colliderect(self.bounds):
            self.kill()
