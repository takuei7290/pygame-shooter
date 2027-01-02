"""敵"""

import math
import random

import pygame

from .image import load_image, make_flash_image
from .settings import (
    ENEMY_AIMED_RATE,
    ENEMY_FIRE_DELAY,
    ENEMY_FIRE_INTERVAL,
    ENEMY_FLAP_COUNT,
    ENEMY_FLAP_SPEED,
    ENEMY_FLASH_TIME,
    ENEMY_HEAD_ANGLE,
    ENEMY_HEAD_COUNT,
    ENEMY_HEAD_FOLLOW,
    ENEMY_HEIGHT,
    ENEMY_HP,
    ENEMY_NECK_LENGTH,
    ENEMY_NECK_Y,
    ENEMY_SPEED,
    ENEMY_WIDTH,
)


class Enemy(pygame.sprite.Sprite):
    def __init__(self, bounds, player):
        super().__init__()
        self.body_images = [
            load_image(f"enemy_body_{i}.png", (ENEMY_WIDTH, ENEMY_HEIGHT))
            for i in range(ENEMY_FLAP_COUNT)
        ]  # 羽ばたきの絵
        self.flap_time = random.random()  # 敵ごとに羽ばたきをずらす
        self.head_images = [
            load_image(f"enemy_head_{i}.png", (ENEMY_WIDTH, ENEMY_HEIGHT))
            for i in range(ENEMY_HEAD_COUNT)
        ]  # 首の絵（0 番が一番左、真ん中が正面）
        self.head_angle = 0  # 最初は正面
        self.image = self.enemy_image()
        x = random.randint(0, bounds.width - ENEMY_WIDTH)
        self.rect = self.image.get_rect(left=x, bottom=bounds.top)
        self.pos = pygame.Vector2(self.rect.center)
        self.bounds = bounds
        self.fire_timer = ENEMY_FIRE_DELAY
        self.aimed = random.random() < ENEMY_AIMED_RATE
        self.hp = ENEMY_HP
        self.flash_timer = 0
        self.player = player

    def update(self, dt):
        self.pos.y += ENEMY_SPEED * dt
        self.rect.center = self.pos
        if self.rect.top > self.bounds.bottom:
            self.kill()
        self.fire_timer -= dt
        self.flash_timer -= dt
        self.flap_time += dt  # 羽ばたきの時間を進める
        rest = self.player_angle() - self.head_angle  # 残りの角度
        self.head_angle += rest * ENEMY_HEAD_FOLLOW * dt  # 残りが大きいほど速く近づく
        self.image = self.enemy_image()  # まず今の姿を作る
        if self.flash_timer > 0:
            self.image = make_flash_image(self.image)  # その絵を白くする

    def player_angle(self):
        direction = (
            pygame.Vector2(self.player.rect.center) - self.pos
        )  # 敵から自機への矢印
        if not self.aimed or direction.y <= 0:  # 狙わない敵と、自機を通り過ぎた敵
            return 0  # 正面を向く
        angle = math.degrees(math.atan2(direction.x, direction.y))
        return max(-ENEMY_HEAD_ANGLE, min(ENEMY_HEAD_ANGLE, angle))

    def body_image(self):
        index = (
            int(self.flap_time * ENEMY_FLAP_SPEED) % ENEMY_FLAP_COUNT
        )  # 今は何番の絵か
        return self.body_images[index]

    def head_image(self):
        ratio = (self.head_angle + ENEMY_HEAD_ANGLE) / (ENEMY_HEAD_ANGLE * 2)
        index = round(ratio * (ENEMY_HEAD_COUNT - 1))  # 最後の番号をかける
        return self.head_images[index]

    def enemy_image(self):
        image = self.body_image().copy()  # 体の絵を写し取る
        image.blit(self.head_image(), (0, 0))  # その上に首を重ねる
        return image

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

    def mouth_pos(self):
        neck = pygame.Vector2(self.rect.center) + (0, ENEMY_NECK_Y)  # 首の付け根
        head = pygame.Vector2(0, ENEMY_NECK_LENGTH).rotate(
            -self.head_angle
        )  # 付け根から口への矢印
        return neck + head
