"""流れる背景"""

import random

import pygame

from .image import load_image
from .settings import (
    BOSS_BG_SLOWDOWN,
    BOSS_BG_SPEED,
    PLANET_APPROACH,
    PLANET_SIZE,
    PLANET_SPEED,
    PLANET_START_Y,
    PLANET_STOP_Y,
    PLANET_X,
    SCREEN_HEIGHT,
    SCREEN_WIDTH,
    STAGE_BG_HEIGHT,
    STAGE_BG_SPEED,
    STAR_COUNT,
    STAR_LENGTH,
    STAR_LIGHT,
    STAR_SPEED,
)


class Nebula:
    def __init__(self):
        self.image = load_image("stage_bg.png", (SCREEN_WIDTH, STAGE_BG_HEIGHT))
        self.y = 0
        self.speed = STAGE_BG_SPEED  # 今の速さ。最初は道中の速さ

    def update(self, dt):
        self.y += self.speed * dt  # 定数ではなく、覚えている速さを使う
        self.y %= STAGE_BG_HEIGHT

    def slow_down(self, dt):
        # 目標の速さとの差を、少しずつ縮める
        self.speed += (BOSS_BG_SPEED - self.speed) * BOSS_BG_SLOWDOWN * dt

    def draw(self, screen):
        screen.blit(self.image, (0, self.y))
        # 1 枚目のすぐ上にもう 1 枚
        screen.blit(self.image, (0, self.y - STAGE_BG_HEIGHT))


class Star:
    def __init__(self):
        self.x = random.uniform(0, SCREEN_WIDTH)  # 画面の左端〜右端
        self.y = random.uniform(0, SCREEN_HEIGHT)  # 画面の上端〜下端
        self.near = random.uniform(0.3, 1)  # 近さ（1 が一番近い）

    def update(self, dt):
        self.y += STAR_SPEED * self.near * dt
        self.y %= SCREEN_HEIGHT

    def draw(self, screen):
        light = round(STAR_LIGHT * self.near)  # 近いほど明るい
        length = STAR_LENGTH * self.near  # 近いほど長い
        color = (light, light, light + 30)  # 少し青っぽくする
        pygame.draw.line(screen, color, (self.x, self.y), (self.x, self.y + length))


class Planet:
    def __init__(self):
        self.image = load_image("planet.png", (PLANET_SIZE, PLANET_SIZE))
        self.y = PLANET_START_Y  # 最初は画面のすぐ上に隠れている

    def update(self, dt):
        rest = PLANET_STOP_Y - self.y  # 残りの距離
        # 近づくほど遅く。ただし最低の速さは残す
        speed = max(rest * PLANET_APPROACH, PLANET_SPEED)
        self.y += speed * dt

    def draw(self, screen):
        screen.blit(self.image, (PLANET_X, self.y))


class Background:
    def __init__(self):
        self.nebula = Nebula()
        self.stars = [Star() for _ in range(STAR_COUNT)]
        self.planet = None

    def show_planet(self):
        self.planet = Planet()  # 惑星を作って持つ

    def update(self, dt):
        self.nebula.update(dt)
        for star in self.stars:
            star.update(dt)
        if self.planet is not None:
            self.planet.update(dt)
            self.nebula.slow_down(dt)  # 惑星に着くので、星雲も遅くする

    def draw(self, screen):
        self.nebula.draw(screen)
        if self.planet is not None:
            self.planet.draw(screen)
        for star in self.stars:
            star.draw(screen)
