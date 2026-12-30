"""敵の弾"""

import pygame


class EnemyBullet(pygame.sprite.Sprite):
    def __init__(self, pos, velocity, image, bounds, shooter=None):
        super().__init__()
        self.image = image
        self.rect = self.image.get_rect(center=pos)
        self.pos = pygame.Vector2(self.rect.center)
        self.velocity = pygame.Vector2(velocity)
        self.bounds = bounds
        self.shooter = shooter

    def update(self, dt):
        self.pos += self.velocity * dt
        self.rect.center = self.pos
        if not self.rect.colliderect(self.bounds):
            self.kill()
