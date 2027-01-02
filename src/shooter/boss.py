"""ボス"""

import math
import random

import pygame

from .image import load_flash_image, load_image
from .settings import (
    BOSS_AIMED_COUNT,
    BOSS_AIMED_INTERVAL,
    BOSS_FAN_COUNT,
    BOSS_FAN_INTERVAL,
    BOSS_GUN_OFFSET_X,
    BOSS_GUN_OFFSET_Y,
    BOSS_HEIGHT,
    BOSS_HP,
    BOSS_MOVE_RANGE,
    BOSS_MOVE_SPEED,
    BOSS_REST_TIME,
    BOSS_SHAKE,
    BOSS_SIGN_TIME,
    BOSS_SPEED,
    BOSS_STOP_Y,
    BOSS_WIDTH,
    ENEMY_FLASH_TIME,
)


class Boss(pygame.sprite.Sprite):
    def __init__(self, bounds):
        super().__init__()
        self.normal_image = load_image("boss.png", (BOSS_WIDTH, BOSS_HEIGHT))
        self.flash_image = load_flash_image("boss.png", (BOSS_WIDTH, BOSS_HEIGHT))
        self.image = self.normal_image  # 最初は普通の絵
        self.rect = self.image.get_rect(midbottom=bounds.midtop)  # 画面のすぐ上
        self.pos = pygame.Vector2(self.rect.center)
        self.hp = BOSS_HP
        self.flash_timer = 0
        self.center_x = bounds.centerx  # 左右に動くときの真ん中
        self.move_time = 0  # 動き始めてからの秒数
        self.attack_timer = BOSS_REST_TIME  # 次に撃てるまでの時間
        self.shots = 0  # 今の攻撃で撃った数
        self.attack = "aimed"  # 今の攻撃（"aimed" か "fan"）

    def update(self, dt):
        self.pos.y += BOSS_SPEED * dt
        self.pos.y = min(self.pos.y, BOSS_STOP_Y)  # この高さより下には行かない
        if self.pos.y >= BOSS_STOP_Y:  # 降り終わった？
            self.move_time += dt
            self.attack_timer -= dt
        self.pos.x = (
            self.center_x + math.sin(self.move_time * BOSS_MOVE_SPEED) * BOSS_MOVE_RANGE
        )
        self.rect.center = self.pos
        if self.is_signing():
            self.rect.x += random.randint(-BOSS_SHAKE, BOSS_SHAKE)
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

    def can_fire(self):
        return self.attack_timer <= 0  # enemy.py の can_fire と同じ

    def is_signing(self):
        return self.shots == 0 and self.attack_timer <= BOSS_SIGN_TIME

    def sign_spots(self):
        if self.attack == "aimed":
            y = self.rect.bottom - BOSS_GUN_OFFSET_Y
            left = (self.rect.centerx - BOSS_GUN_OFFSET_X, y)
            right = (self.rect.centerx + BOSS_GUN_OFFSET_X, y)
            return [left, right]
        return [self.rect.midbottom]

    def reload(self):
        if self.attack == "aimed":
            count, interval, next_attack = BOSS_AIMED_COUNT, BOSS_AIMED_INTERVAL, "fan"
        else:
            count, interval, next_attack = BOSS_FAN_COUNT, BOSS_FAN_INTERVAL, "aimed"
        self.shots += 1
        if self.shots >= count:  # 決めた数を撃ち終わった？
            self.shots = 0  # 次のために数え直す
            self.attack_timer = BOSS_REST_TIME  # 長い休み
            self.attack = next_attack  # 次の攻撃に切り替える
        else:
            self.attack_timer = interval  # 次の 1 発までの短い間

    def gun_pos(self):
        if self.shots % 2 == 0:  # 偶数なら左の手
            x = self.rect.centerx - BOSS_GUN_OFFSET_X
        else:  # 奇数なら右の手
            x = self.rect.centerx + BOSS_GUN_OFFSET_X
        return (x, self.rect.bottom - BOSS_GUN_OFFSET_Y)
