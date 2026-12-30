"""跳ね返した弾（ねらう敵へ少しずつ曲がる）"""

import pygame

from .enemy_bullet import EnemyBullet
from .settings import REFLECT_TURN_SPEED


class ReflectedBullet(EnemyBullet):
    def __init__(self, pos, velocity, image, bounds, target):
        super().__init__(pos, velocity, image, bounds)
        self.target = target  # ねらう敵（いなければ None）

    def update(self, dt):
        if self.target is not None and self.target.alive():
            to_target = pygame.Vector2(self.target.rect.center) - self.pos
            angle = self.velocity.angle_to(to_target)
            angle = (angle + 180) % 360 - 180
            max_turn = REFLECT_TURN_SPEED * dt
            angle = max(-max_turn, min(angle, max_turn))
            self.velocity = self.velocity.rotate(angle)
        super().update(dt)
