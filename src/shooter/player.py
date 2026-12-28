"""自機"""

import pygame

from .image import load_image
from .settings import (
    PLAYER_BLINK_INTERVAL,
    PLAYER_BOTTOM_MARGIN,
    PLAYER_HEIGHT,
    PLAYER_INVINCIBLE_TIME,
    PLAYER_LIVES,
    PLAYER_SPEED,
    PLAYER_WIDTH,
)


class Player(pygame.sprite.Sprite):
    def __init__(self, bounds):
        super().__init__()
        self.normal_image = load_image("player.png", (PLAYER_WIDTH, PLAYER_HEIGHT))
        self.blank_image = pygame.Surface(
            (PLAYER_WIDTH, PLAYER_HEIGHT), pygame.SRCALPHA
        )
        self.image = self.normal_image
        self.rect = self.image.get_rect(
            midbottom=(bounds.centerx, bounds.bottom - PLAYER_BOTTOM_MARGIN)
        )
        self.pos = pygame.Vector2(self.rect.center)
        self.bounds = bounds
        self.lives = PLAYER_LIVES
        self.invincible_timer = 0  # 最初は無敵ではない

    def update(self, dt):
        keys = pygame.key.get_pressed()
        direction = pygame.Vector2(0, 0)
        if keys[pygame.K_LEFT]:
            direction.x -= 1
        if keys[pygame.K_RIGHT]:
            direction.x += 1
        if keys[pygame.K_UP]:
            direction.y -= 1
        if keys[pygame.K_DOWN]:
            direction.y += 1
        if direction.length() > 0:
            direction = direction.normalize()
        self.pos += direction * PLAYER_SPEED * dt
        self.rect.center = self.pos
        before = self.rect.center
        self.rect.clamp_ip(self.bounds)
        if self.rect.center != before:
            self.pos = pygame.Vector2(self.rect.center)
        self.invincible_timer -= dt
        if (
            self.is_invincible()
            and int(self.invincible_timer / PLAYER_BLINK_INTERVAL) % 2 == 0
        ):
            self.image = self.blank_image
        else:
            self.image = self.normal_image

    def is_invincible(self):
        return self.invincible_timer > 0

    def hit(self):
        self.lives -= 1
        self.invincible_timer = PLAYER_INVINCIBLE_TIME
