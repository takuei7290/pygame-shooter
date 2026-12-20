"""画像の読み込み"""

from functools import cache

import pygame

from .settings import ASSETS_DIR


@cache
def load_image(name, size):
    image = pygame.image.load(ASSETS_DIR / name).convert_alpha()
    return pygame.transform.scale(image, size)
