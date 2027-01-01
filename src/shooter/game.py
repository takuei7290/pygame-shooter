"""ゲームループと全体の管理（監督）"""

import pygame

from . import controls
from .scenes import TitleScene
from .settings import (
    FPS,
    SCREEN_HEIGHT,
    SCREEN_WIDTH,
    TITLE,
)


class Game:
    def __init__(self):
        pygame.init()
        controls.init()
        pygame.display.set_caption(TITLE)
        self.screen = pygame.display.set_mode(
            (SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SCALED, vsync=1
        )
        pygame.key.stop_text_input()  # 文字入力を止める（日本語入力にキーを取られないように）
        self.clock = pygame.time.Clock()
        self.running = True
        self.scene = TitleScene(self)

    def change_scene(self, scene):
        self.scene = scene

    def run(self):
        while self.running:
            dt = self.clock.tick(FPS) / 1000
            self.handle_events()
            self.scene.update(dt)
            self.scene.draw(self.screen)
            pygame.display.flip()
        pygame.quit()

    def quit(self):
        self.running = False

    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.quit()
            else:
                self.scene.handle_event(event)
