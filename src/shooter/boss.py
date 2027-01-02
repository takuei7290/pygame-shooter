"""ボス"""

import math

import pygame

from .image import load_image, make_flash_image
from .settings import (
    BOSS_AIMED_COUNT,
    BOSS_AIMED_INTERVAL,
    BOSS_FAN_COUNT,
    BOSS_FAN_INTERVAL,
    BOSS_FLAP_COUNT,
    BOSS_FLAP_SPEED,
    BOSS_GUN_OFFSET_X,
    BOSS_GUN_OFFSET_Y,
    BOSS_HEAD_ANGLE,
    BOSS_HEAD_COUNT,
    BOSS_HEAD_FOLLOW,
    BOSS_HEIGHT,
    BOSS_HP,
    BOSS_MOVE_RANGE,
    BOSS_MOVE_SPEED,
    BOSS_NECK_LENGTH,
    BOSS_NECK_PULL,
    BOSS_NECK_PUSH,
    BOSS_NECK_Y,
    BOSS_PULL_SPEED,
    BOSS_PULL_TIME,
    BOSS_PUSH_SPEED,
    BOSS_PUSH_TIME,
    BOSS_REST_TIME,
    BOSS_RETURN_SPEED,
    BOSS_SIGN_TIME,
    BOSS_SPEED,
    BOSS_STOP_Y,
    BOSS_WIDTH,
    ENEMY_FLASH_TIME,
)


class Boss(pygame.sprite.Sprite):
    def __init__(self, bounds, player):
        super().__init__()
        self.body_images = [
            load_image(f"boss_body_{i}.png", (BOSS_WIDTH, BOSS_HEIGHT))
            for i in range(BOSS_FLAP_COUNT)
        ]  # 羽ばたきの絵（0 番から順番に）
        self.flap_time = 0
        self.head_images = [
            load_image(f"boss_head_{i}.png", (BOSS_WIDTH, BOSS_HEIGHT))
            for i in range(BOSS_HEAD_COUNT)
        ]  # 首の絵（0 番が一番左、真ん中が正面）
        self.head_angle = 0
        self.neck_push = 0
        self.image = self.dragon_image()
        self.rect = self.image.get_rect(midbottom=bounds.midtop)  # 画面のすぐ上
        self.pos = pygame.Vector2(self.rect.center)
        self.hp = BOSS_HP
        self.flash_timer = 0
        self.center_x = bounds.centerx  # 左右に動くときの真ん中
        self.move_time = 0  # 動き始めてからの秒数
        self.attack_timer = BOSS_REST_TIME  # 次に撃てるまでの時間
        self.shots = 0  # 今の攻撃で撃った数
        self.attack = "aimed"  # 今の攻撃（"aimed" か "fan"）
        self.player = player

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
        self.flash_timer -= dt
        self.flap_time += dt
        rest = (
            self.player_angle() - self.head_angle
        )  # 残りの角度（向きたい角度 − 今の角度）
        self.head_angle += rest * BOSS_HEAD_FOLLOW * dt  # 残りが大きいほど速く近づく
        self.move_neck(dt)  # 首を伸び縮みさせる
        self.image = self.dragon_image()  # まず今の姿を作る
        if self.flash_timer > 0:
            self.image = make_flash_image(self.image)  # その絵を白くする

    def move_neck(self, dt):
        if self.attack_timer < BOSS_PUSH_TIME:  # 撃つ直前：伸ばす
            goal, speed = BOSS_NECK_PUSH[self.attack], BOSS_PUSH_SPEED
        elif self.attack_timer < BOSS_PULL_TIME:  # その前：縮めてためる
            goal, speed = BOSS_NECK_PULL[self.attack], BOSS_PULL_SPEED
        else:  # ふだん：元の長さへ戻る
            goal, speed = 0, BOSS_RETURN_SPEED
        self.neck_push += (goal - self.neck_push) * min(1, speed * dt)

    def player_angle(self):
        direction = (
            pygame.Vector2(self.player.rect.center) - self.pos
        )  # ボスから自機への矢印
        angle = math.degrees(math.atan2(direction.x, direction.y))  # 矢印の角度（度）
        return max(-BOSS_HEAD_ANGLE, min(BOSS_HEAD_ANGLE, angle))  # -38〜38 に収める

    def body_image(self):
        index = (
            int(self.flap_time * BOSS_FLAP_SPEED) % BOSS_FLAP_COUNT
        )  # 今は何番の絵か
        return self.body_images[index]

    def head_image(self):
        ratio = (self.head_angle + BOSS_HEAD_ANGLE) / (BOSS_HEAD_ANGLE * 2)
        index = round(ratio * (BOSS_HEAD_COUNT - 1))  # 最後の番号をかける
        return self.head_images[index]

    def dragon_image(self):
        image = self.body_image().copy()  # 体の絵を写し取る
        shift = pygame.Vector2(0, self.neck_push).rotate(
            -self.head_angle
        )  # 首をずらす分
        image.blit(self.head_image(), shift)  # ずらして首を重ねる
        return image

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
        return [self.mouth_pos()]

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

    def mouth_pos(self):
        neck = pygame.Vector2(self.rect.center) + (0, BOSS_NECK_Y)  # 首の付け根
        head = pygame.Vector2(0, BOSS_NECK_LENGTH + self.neck_push).rotate(
            -self.head_angle
        )  # 付け根から口への矢印
        return neck + head
