"""流れる背景"""

import random

import pygame

from .image import load_image
from .settings import (
    SCREEN_HEIGHT,
    SCREEN_WIDTH,
    STAGE_BG_HEIGHT,
    STAGE_BG_SPEED,
    STAR_COUNT,
    STAR_LENGTH,
    STAR_LIGHT,
    STAR_SPEED,
)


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


class Background:
    def __init__(self):
        self.image = load_image("stage_bg.png", (SCREEN_WIDTH, STAGE_BG_HEIGHT))
        self.y = 0
        self.stars = [Star() for _ in range(STAR_COUNT)]

    def update(self, dt):
        self.y += STAGE_BG_SPEED * dt
        self.y %= STAGE_BG_HEIGHT
        for star in self.stars:
            star.update(dt)

    def draw(self, screen):
        screen.blit(self.image, (0, self.y))
        screen.blit(self.image, (0, self.y - STAGE_BG_HEIGHT))
        for star in self.stars:
            star.draw(screen)
