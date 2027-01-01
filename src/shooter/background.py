"""流れる背景"""

from .image import load_image
from .settings import SCREEN_WIDTH, STAGE_BG_HEIGHT


class Background:
    def __init__(self):
        self.image = load_image("stage_bg.png", (SCREEN_WIDTH, STAGE_BG_HEIGHT))

    def draw(self, screen):
        screen.blit(self.image, (0, 0))
