"""自機"""

import pygame

from . import controls
from .image import load_image
from .settings import (
    ENERGY_FIRE_COST,
    ENERGY_MAX,
    ENERGY_PARRY_GAIN,
    ENERGY_REGEN_DELAY,
    GAUGE_MAX,
    GAUGE_PARRY_GAIN,
    PARRY_COOLDOWN,
    PARRY_RADIUS,
    PARRY_WINDOW,
    PLAYER_BLINK_INTERVAL,
    PLAYER_BOTTOM_MARGIN,
    PLAYER_HEIGHT,
    PLAYER_INVINCIBLE_TIME,
    PLAYER_LIVES,
    PLAYER_SPEED,
    PLAYER_WIDTH,
    POWER_RADIUS,
    POWER_TIME,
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
        self.parry_timer = 0  # 最初はパリィしていない
        self.regen_timer = 0  # 最初から回復できる
        self.parry_cooldown = 0  # 最初からパリィできる
        self.energy = ENERGY_MAX
        self.gauge = 0  # 最初は空
        self.power_timer = 0  # 最初は強化していない

    def update(self, dt):
        direction = controls.get_move()
        self.pos += direction * PLAYER_SPEED * dt
        self.rect.center = self.pos
        before = self.rect.center
        self.rect.clamp_ip(self.bounds)
        if self.rect.center != before:
            self.pos = pygame.Vector2(self.rect.center)
        self.invincible_timer -= dt
        self.parry_timer -= dt
        self.power_timer -= dt
        self.regen_timer -= dt
        self.parry_cooldown -= dt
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

    def try_parry(self):
        if self.parry_cooldown > 0:
            return  # まだ待ち時間中なので何もしない
        self.parry_timer = PARRY_WINDOW
        self.parry_cooldown = PARRY_WINDOW + PARRY_COOLDOWN

    def is_parrying(self):
        return self.parry_timer > 0 or self.is_powered()

    def has_energy(self):
        return self.energy >= ENERGY_FIRE_COST

    def use_energy(self):
        self.energy -= ENERGY_FIRE_COST
        self.regen_timer = ENERGY_REGEN_DELAY  # 撃ったので、待ち時間を入れる

    def can_regen(self):
        return self.regen_timer <= 0  # 待ち時間が終わった？（is_invincible の反対）

    def recharge(self, amount):
        self.energy = min(self.energy + amount, ENERGY_MAX)

    def parry_success(self):
        self.parry_cooldown = 0
        self.parry_timer = PARRY_WINDOW
        self.recharge(ENERGY_PARRY_GAIN)
        if not self.is_powered():
            self.gauge = min(self.gauge + GAUGE_PARRY_GAIN, GAUGE_MAX)

    def is_powered(self):
        return self.power_timer > 0

    def is_gauge_full(self):
        return self.gauge >= GAUGE_MAX

    def use_special(self):
        self.gauge = 0
        self.power_timer = POWER_TIME

    def parry_radius(self):
        if self.is_powered():
            return POWER_RADIUS
        return PARRY_RADIUS
