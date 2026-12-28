"""画像の読み込み"""

from functools import cache

import pygame

from .settings import ASSETS_DIR


@cache
def load_image(name, size):
    image = pygame.image.load(ASSETS_DIR / name).convert_alpha()
    return pygame.transform.scale(image, size)


@cache
def load_flash_image(name, size):
    image = load_image(name, size)
    mask = pygame.mask.from_surface(image)
    return mask.to_surface(setcolor=(255, 255, 255, 255), unsetcolor=(0, 0, 0, 0))
