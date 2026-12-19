"""弾"""

import pygame

from .settings import ASSETS_DIR, BULLET_HEIGHT, BULLET_SPEED, BULLET_WIDTH


class Bullet(pygame.sprite.Sprite):
    def __init__(self, pos):
        super().__init__()
        image = pygame.image.load(ASSETS_DIR / "bullet.png").convert_alpha()
        self.image = pygame.transform.scale(image, (BULLET_WIDTH, BULLET_HEIGHT))
        self.rect = self.image.get_rect(midbottom=pos)
        self.pos = pygame.Vector2(self.rect.center)

    def update(self, dt):
        self.pos.y -= BULLET_SPEED * dt
        self.rect.center = self.pos
        if self.rect.bottom < 0:
            self.kill()
