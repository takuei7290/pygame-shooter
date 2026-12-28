"""入力をまとめる（キーボードとコントローラー）"""

import pygame

from .settings import (
    PAD_AXIS_X,
    PAD_AXIS_Y,
    PAD_AXIS_ZR,
    PAD_BUTTON_A,
    PAD_BUTTON_DOWN,
    PAD_BUTTON_LEFT,
    PAD_BUTTON_PLUS,
    PAD_BUTTON_RIGHT,
    PAD_BUTTON_UP,
    PAD_STICK_THRESHOLD,
    PAD_TRIGGER_THRESHOLD,
)

pads = []  # つながっているコントローラー


def init():
    for i in range(pygame.joystick.get_count()):
        pads.append(pygame.joystick.Joystick(i))


def get_move():
    keys = pygame.key.get_pressed()
    direction = pygame.Vector2(0, 0)
    if (
        keys[pygame.K_LEFT]
        or any(pad.get_button(PAD_BUTTON_LEFT) for pad in pads)
        or any(pad.get_axis(PAD_AXIS_X) < -PAD_STICK_THRESHOLD for pad in pads)
    ):
        direction.x -= 1
    if (
        keys[pygame.K_RIGHT]
        or any(pad.get_button(PAD_BUTTON_RIGHT) for pad in pads)
        or any(pad.get_axis(PAD_AXIS_X) > PAD_STICK_THRESHOLD for pad in pads)
    ):
        direction.x += 1
    if (
        keys[pygame.K_UP]
        or any(pad.get_button(PAD_BUTTON_UP) for pad in pads)
        or any(pad.get_axis(PAD_AXIS_Y) < -PAD_STICK_THRESHOLD for pad in pads)
    ):
        direction.y -= 1
    if (
        keys[pygame.K_DOWN]
        or any(pad.get_button(PAD_BUTTON_DOWN) for pad in pads)
        or any(pad.get_axis(PAD_AXIS_Y) > PAD_STICK_THRESHOLD for pad in pads)
    ):
        direction.y += 1
    if direction.length() > 0:
        direction = direction.normalize()
    return direction


def is_fire_held():
    keys = pygame.key.get_pressed()
    return keys[pygame.K_SPACE] or any(
        pad.get_axis(PAD_AXIS_ZR) > PAD_TRIGGER_THRESHOLD for pad in pads
    )


def is_parry(event):
    return (event.type == pygame.KEYDOWN and event.key == pygame.K_z) or (
        event.type == pygame.JOYBUTTONDOWN and event.button == PAD_BUTTON_A
    )


def is_start(event):
    # キーボードはスペース、プロコンは A か ＋
    return (event.type == pygame.KEYDOWN and event.key == pygame.K_SPACE) or (
        event.type == pygame.JOYBUTTONDOWN
        and event.button in (PAD_BUTTON_A, PAD_BUTTON_PLUS)
    )


def is_retry(event):
    # キーボードは R、プロコンは ＋ だけ
    return (event.type == pygame.KEYDOWN and event.key == pygame.K_r) or (
        event.type == pygame.JOYBUTTONDOWN and event.button == PAD_BUTTON_PLUS
    )
