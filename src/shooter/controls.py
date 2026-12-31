"""入力をまとめる（キーボードとコントローラー）"""

import pygame

from .settings import (
    PAD_AXIS_X,
    PAD_AXIS_Y,
    PAD_AXIS_ZR,
    PAD_BUTTON_A,
    PAD_BUTTON_B,
    PAD_BUTTON_DOWN,
    PAD_BUTTON_LEFT,
    PAD_BUTTON_PLUS,
    PAD_BUTTON_RIGHT,
    PAD_BUTTON_UP,
    PAD_SNAP_ANGLE,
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
    if keys[pygame.K_LEFT] or any(pad.get_button(PAD_BUTTON_LEFT) for pad in pads):
        direction.x -= 1
    if keys[pygame.K_RIGHT] or any(pad.get_button(PAD_BUTTON_RIGHT) for pad in pads):
        direction.x += 1
    if keys[pygame.K_UP] or any(pad.get_button(PAD_BUTTON_UP) for pad in pads):
        direction.y -= 1
    if keys[pygame.K_DOWN] or any(pad.get_button(PAD_BUTTON_DOWN) for pad in pads):
        direction.y += 1
    for pad in pads:
        stick = pygame.Vector2(pad.get_axis(PAD_AXIS_X), pad.get_axis(PAD_AXIS_Y))
        if stick.length() > PAD_STICK_THRESHOLD:
            angle = stick.as_polar()[1]
            nearest = round(angle / 90) * 90
            if abs(angle - nearest) <= PAD_SNAP_ANGLE:
                angle = nearest
            direction += pygame.Vector2.from_polar((1, angle))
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


def is_special(event):
    # キーボードは X、プロコンは B
    return (event.type == pygame.KEYDOWN and event.key == pygame.K_x) or (
        event.type == pygame.JOYBUTTONDOWN and event.button == PAD_BUTTON_B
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


def is_pause(event):
    # キーボードは ESC か P、プロコンは ＋
    return (
        event.type == pygame.KEYDOWN and event.key in (pygame.K_ESCAPE, pygame.K_p)
    ) or (event.type == pygame.JOYBUTTONDOWN and event.button == PAD_BUTTON_PLUS)


def is_menu_up(event):
    # キーボードは ↑、プロコンは十字の上
    return (event.type == pygame.KEYDOWN and event.key == pygame.K_UP) or (
        event.type == pygame.JOYBUTTONDOWN and event.button == PAD_BUTTON_UP
    )


def is_menu_down(event):
    # キーボードは ↓、プロコンは十字の下
    return (event.type == pygame.KEYDOWN and event.key == pygame.K_DOWN) or (
        event.type == pygame.JOYBUTTONDOWN and event.button == PAD_BUTTON_DOWN
    )


def is_confirm(event):
    # キーボードはエンターか Z、プロコンは A
    return (
        event.type == pygame.KEYDOWN and event.key in (pygame.K_RETURN, pygame.K_z)
    ) or (event.type == pygame.JOYBUTTONDOWN and event.button == PAD_BUTTON_A)


def is_quit(event):
    # キーボードは ESC（プロコンにはない）
    return event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE
