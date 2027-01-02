"""場面（シーン）"""

import pygame

from . import controls
from .background import Background
from .boss import Boss
from .bullet import Bullet
from .enemy import Enemy
from .enemy_bullet import EnemyBullet
from .image import load_image
from .player import Player
from .reflected_bullet import ReflectedBullet
from .settings import (
    BG_COLOR,
    BOSS_BAR_COLOR,
    BOSS_BAR_POS,
    BOSS_BAR_SIZE,
    BOSS_FAN_ANGLES,
    BOSS_HP,
    BOSS_SCORE,
    BOSS_SIGN_COLORS,
    BOSS_SIGN_RADIUS,
    BOSS_SIGN_TIME,
    BULLET_DAMAGE,
    CLEAR_COLOR,
    CLEAR_FONT_SIZE,
    CLEAR_SCORE_OFFSET_Y,
    ENEMY_AIMED_BULLET_HEIGHT,
    ENEMY_AIMED_BULLET_SPEED,
    ENEMY_AIMED_BULLET_WIDTH,
    ENEMY_BULLET_HEIGHT,
    ENEMY_BULLET_SPEED,
    ENEMY_BULLET_WIDTH,
    ENEMY_SCORE,
    ENEMY_SPAWN_INTERVAL,
    ENERGY_BAR_BG_COLOR,
    ENERGY_BAR_COLOR,
    ENERGY_BAR_POS,
    ENERGY_BAR_SIZE,
    ENERGY_MAX,
    ENERGY_REGEN,
    FIRE_INTERVAL,
    GAME_OVER_COLOR,
    GAME_OVER_FONT_SIZE,
    GAUGE_BAR_COLOR,
    GAUGE_BAR_FULL_COLOR,
    GAUGE_BAR_POS,
    GAUGE_MAX,
    LIVES_POS,
    MENU_COLOR,
    MENU_FONT_SIZE,
    MENU_SELECTED_COLOR,
    MENU_SPACING,
    PARRY_COLOR,
    PAUSE_FONT_SIZE,
    PAUSE_OVERLAY_ALPHA,
    PAUSE_TITLE_OFFSET_Y,
    POWER_TEXT_POS,
    REFLECT_BULLET_HEIGHT,
    REFLECT_BULLET_WIDTH,
    REFLECT_DAMAGE,
    REFLECT_SPEED,
    SCORE_COLOR,
    SCORE_FONT_SIZE,
    SCORE_POS,
    STAGE_TIME,
    START_COLOR,
    START_FONT_SIZE,
    START_OFFSET_Y,
    TITLE,
    TITLE_COLOR,
    TITLE_FONT_SIZE,
    WARNING_COLOR,
    WARNING_FONT_SIZE,
    WARNING_TIME,
)


class Scene:
    def __init__(self, game):
        self.game = game

    def handle_event(self, event):
        pass

    def update(self, dt):
        pass

    def draw(self, screen):
        pass


class PlayScene(Scene):
    def __init__(self, game):
        super().__init__(game)
        self.font = pygame.font.Font(None, SCORE_FONT_SIZE)
        self.all_sprites = pygame.sprite.Group()
        self.player = Player(self.game.screen.get_rect())
        self.all_sprites.add(self.player)
        self.bullets = pygame.sprite.Group()
        self.enemies = pygame.sprite.Group()
        self.enemy_bullets = pygame.sprite.Group()
        self.reflected_bullets = pygame.sprite.Group()
        self.fire_timer = 0
        self.score = 0
        self.background = Background()

    def shoot(self):
        bullet = Bullet(self.player.rect.midtop)
        self.all_sprites.add(bullet)
        self.bullets.add(bullet)

    def add_enemy_bullet(self, pos, velocity, image, shooter):
        bullet = EnemyBullet(pos, velocity, image, self.game.screen.get_rect(), shooter)
        self.all_sprites.add(bullet)
        self.enemy_bullets.add(bullet)

    def enemy_shoot(self, enemy):
        velocity = (0, ENEMY_BULLET_SPEED)
        image = load_image(
            "enemy_bullet.png", (ENEMY_BULLET_WIDTH, ENEMY_BULLET_HEIGHT)
        )
        if enemy.aimed:
            direction = pygame.Vector2(self.player.rect.center) - pygame.Vector2(
                enemy.rect.center
            )
            if direction.length() > 0:
                velocity = direction.normalize() * ENEMY_AIMED_BULLET_SPEED
                image = load_image(
                    "aimed_bullet.png",
                    (ENEMY_AIMED_BULLET_WIDTH, ENEMY_AIMED_BULLET_HEIGHT),
                )
        self.add_enemy_bullet(enemy.rect.midbottom, velocity, image, enemy)
        enemy.reload()

    def update_enemies(self, dt):
        pass

    def hit_player(self):
        self.player.hit()
        if self.player.lives <= 0:
            self.game.change_scene(GameOverScene(self.game, self))

    def handle_event(self, event):
        if controls.is_parry(event):
            self.player.try_parry()
        elif controls.is_special(event) and self.player.is_gauge_full():
            self.player.use_special()
        elif controls.is_pause(event):
            self.game.change_scene(PauseScene(self.game, self))

    def update(self, dt):
        self.background.update(dt)
        self.update_enemies(dt)
        self.fire_timer -= dt
        if self.player.can_regen():
            self.player.recharge(ENERGY_REGEN * dt)
        if (
            controls.is_fire_held()
            and self.fire_timer <= 0
            and self.player.has_energy()
        ):
            self.shoot()
            self.player.use_energy()
            self.fire_timer = FIRE_INTERVAL
        self.all_sprites.update(dt)
        for enemy in self.enemies:
            if enemy.can_fire():
                self.enemy_shoot(enemy)
        if self.player.is_parrying():
            center = pygame.Vector2(self.player.rect.center)
            for bullet in self.enemy_bullets:
                if center.distance_to(bullet.rect.center) <= self.player.parry_radius():
                    bullet.kill()
                    reflected = ReflectedBullet(
                        bullet.rect.center,
                        (0, -REFLECT_SPEED),
                        load_image(
                            "reflect_bullet.png",
                            (REFLECT_BULLET_WIDTH, REFLECT_BULLET_HEIGHT),
                        ),
                        self.game.screen.get_rect(),
                        bullet.shooter,
                    )
                    self.all_sprites.add(reflected)
                    self.reflected_bullets.add(reflected)
                    self.player.parry_success()
        hits = pygame.sprite.groupcollide(self.enemies, self.bullets, False, True)
        for enemy, bullets in hits.items():
            if enemy.damage(BULLET_DAMAGE * len(bullets)):
                self.score += ENEMY_SCORE
        reflect_hits = pygame.sprite.groupcollide(
            self.enemies, self.reflected_bullets, False, False
        )
        for enemy in reflect_hits:
            if enemy.damage(REFLECT_DAMAGE):
                self.score += ENEMY_SCORE
        if not self.player.is_invincible():
            hit_enemies = pygame.sprite.spritecollide(
                self.player, self.enemies, True, pygame.sprite.collide_mask
            )
            hit_bullets = pygame.sprite.spritecollide(
                self.player, self.enemy_bullets, True, pygame.sprite.collide_mask
            )
            if hit_enemies or hit_bullets:
                self.hit_player()

    def draw(self, screen):
        self.background.draw(screen)
        self.all_sprites.draw(screen)
        score_image = self.font.render(f"SCORE: {self.score}", True, SCORE_COLOR)
        screen.blit(score_image, SCORE_POS)
        lives_image = self.font.render(f"LIVES: {self.player.lives}", True, SCORE_COLOR)
        screen.blit(lives_image, LIVES_POS)
        x, y = ENERGY_BAR_POS
        width, height = ENERGY_BAR_SIZE
        pygame.draw.rect(screen, ENERGY_BAR_BG_COLOR, (x, y, width, height))
        fill_width = width * self.player.energy / ENERGY_MAX
        pygame.draw.rect(screen, ENERGY_BAR_COLOR, (x, y, fill_width, height))
        x, y = GAUGE_BAR_POS
        pygame.draw.rect(screen, ENERGY_BAR_BG_COLOR, (x, y, width, height))
        if self.player.is_gauge_full():
            gauge_color = GAUGE_BAR_FULL_COLOR
        else:
            gauge_color = GAUGE_BAR_COLOR
        gauge_width = width * self.player.gauge / GAUGE_MAX
        pygame.draw.rect(screen, gauge_color, (x, y, gauge_width, height))
        if self.player.is_powered():
            power_image = self.font.render(
                f"POWER: {self.player.power_timer:.1f}", True, PARRY_COLOR
            )
            screen.blit(power_image, POWER_TEXT_POS)
        if self.player.is_parrying():
            pygame.draw.circle(
                screen,
                PARRY_COLOR,
                self.player.rect.center,
                self.player.parry_radius(),
                2,
            )


class StageScene(PlayScene):
    def __init__(self, game):
        super().__init__(game)
        self.spawn_timer = 0
        self.stage_timer = 0

    def spawn_enemy(self):
        enemy = Enemy(self.game.screen.get_rect())
        self.all_sprites.add(enemy)
        self.enemies.add(enemy)

    def update_enemies(self, dt):
        self.stage_timer += dt
        if self.stage_timer < STAGE_TIME:
            self.spawn_timer += dt
            if self.spawn_timer >= ENEMY_SPAWN_INTERVAL:
                self.spawn_enemy()
                self.spawn_timer -= ENEMY_SPAWN_INTERVAL

    def is_finished(self):
        return (
            self.stage_timer >= STAGE_TIME  # 道中の時間が過ぎた
            and not self.enemies  # 敵がいない
            and not self.enemy_bullets  # 敵の弾もない
        )

    def update(self, dt):
        if self.is_finished():
            self.game.change_scene(
                BossScene(self.game, self)
            )  # 引き継ぎ元として自分を渡す
        else:
            super().update(dt)  # いつもどおり、親の update に任せる


class BossScene(PlayScene):
    def __init__(self, game, stage_scene):
        super().__init__(game)
        self.player = stage_scene.player
        self.all_sprites = stage_scene.all_sprites  # 描画と更新をするグループ
        self.bullets = stage_scene.bullets  # 飛んでいる自機の弾
        self.reflected_bullets = stage_scene.reflected_bullets  # 飛んでいる反射弾
        self.score = stage_scene.score
        self.background = stage_scene.background
        self.background.show_planet()
        self.fire_timer = stage_scene.fire_timer  # 次に撃てるまでの時間
        self.warning_timer = WARNING_TIME  # WARNING を表示する残り秒数
        self.warning_font = pygame.font.Font(None, WARNING_FONT_SIZE)
        self.boss = None  # まだ出ていない

    def update_enemies(self, dt):
        self.warning_timer -= dt
        if self.warning_timer <= 0 and self.boss is None:
            self.boss = Boss(self.game.screen.get_rect(), self.player)
            self.all_sprites.add(self.boss)

    def update(self, dt):
        super().update(dt)  # まず親に、いつもの更新をしてもらう
        if self.boss is not None and self.boss.alive():
            if self.boss.can_fire():
                if self.boss.attack == "aimed":
                    self.boss_shoot()
                else:
                    self.boss_shoot_fan()
            if not self.player.is_invincible() and pygame.sprite.collide_mask(
                self.player, self.boss
            ):
                self.hit_player()
            self.hit_boss()

    def boss_shoot(self):
        pos = self.boss.gun_pos()  # 左右どちらかの手の先
        direction = pygame.Vector2(self.player.rect.center) - pygame.Vector2(pos)
        if direction.length() > 0:
            velocity = direction.normalize() * ENEMY_AIMED_BULLET_SPEED
            image = load_image(
                "aimed_bullet.png",
                (ENEMY_AIMED_BULLET_WIDTH, ENEMY_AIMED_BULLET_HEIGHT),
            )
            self.add_enemy_bullet(pos, velocity, image, self.boss)
        self.boss.reload()  # 「撃ったよ」と伝える

    def boss_shoot_fan(self):
        image = load_image(
            "enemy_bullet.png", (ENEMY_BULLET_WIDTH, ENEMY_BULLET_HEIGHT)
        )
        for angle in BOSS_FAN_ANGLES:
            turn = angle - self.boss.head_angle
            velocity = pygame.Vector2(0, ENEMY_BULLET_SPEED).rotate(turn)
            turned = pygame.transform.rotate(image, -turn)  # 弾の絵も飛ぶ向きに傾ける
            pos = self.boss.mouth_pos() + velocity.normalize() * (
                ENEMY_BULLET_HEIGHT / 2
            )
            self.add_enemy_bullet(pos, velocity, turned, self.boss)
        self.boss.reload()  # 「撃ったよ」と伝える

    def hit_boss(self):
        bullets = pygame.sprite.spritecollide(
            self.boss, self.bullets, True, pygame.sprite.collide_mask
        )
        reflected = pygame.sprite.spritecollide(
            self.boss, self.reflected_bullets, True, pygame.sprite.collide_mask
        )
        damage = BULLET_DAMAGE * len(bullets) + REFLECT_DAMAGE * len(reflected)
        if damage > 0 and self.boss.damage(damage):
            self.score += BOSS_SCORE
            self.game.change_scene(ClearScene(self.game, self))

    def draw(self, screen):
        super().draw(screen)  # まず親に、いつもの画面を描いてもらう
        if self.warning_timer > 0:
            text = self.warning_font.render("WARNING", True, WARNING_COLOR)
            text_rect = text.get_rect(center=screen.get_rect().center)
            screen.blit(text, text_rect)
        if self.boss is not None and self.boss.alive():
            x, y = BOSS_BAR_POS
            width, height = BOSS_BAR_SIZE
            pygame.draw.rect(screen, ENERGY_BAR_BG_COLOR, (x, y, width, height))
            fill_width = width * self.boss.hp / BOSS_HP  # 幅 × 今の HP ÷ 最大の HP
            pygame.draw.rect(screen, BOSS_BAR_COLOR, (x, y, fill_width, height))
            if self.boss.is_signing():
                color = BOSS_SIGN_COLORS[self.boss.attack]
                radius = BOSS_SIGN_RADIUS * (
                    1 - self.boss.attack_timer / BOSS_SIGN_TIME
                )
                for spot in self.boss.sign_spots():
                    pygame.draw.circle(screen, color, spot, radius)


class GameOverScene(Scene):
    def __init__(self, game, play_scene):
        super().__init__(game)
        self.play_scene = play_scene
        self.font = pygame.font.Font(None, GAME_OVER_FONT_SIZE)

    def handle_event(self, event):
        if controls.is_retry(event):
            self.game.change_scene(StageScene(self.game))
        elif controls.is_quit(event):
            self.game.quit()

    def draw(self, screen):
        self.play_scene.draw(screen)
        text = self.font.render("GAME OVER", True, GAME_OVER_COLOR)
        text_rect = text.get_rect(center=screen.get_rect().center)
        screen.blit(text, text_rect)


class ClearScene(Scene):
    def __init__(self, game, play_scene):
        super().__init__(game)
        self.play_scene = play_scene
        self.title_font = pygame.font.Font(None, CLEAR_FONT_SIZE)
        self.score_font = pygame.font.Font(None, SCORE_FONT_SIZE)

    def handle_event(self, event):
        if controls.is_retry(event):
            self.game.change_scene(StageScene(self.game))
        elif controls.is_quit(event):
            self.game.quit()

    def draw(self, screen):
        self.play_scene.draw(screen)  # 止まった画面を先に描く
        center_x, center_y = screen.get_rect().center

        title = self.title_font.render("GAME CLEAR", True, CLEAR_COLOR)
        screen.blit(title, title.get_rect(center=(center_x, center_y)))

        score = self.score_font.render(
            f"SCORE: {self.play_scene.score}", True, SCORE_COLOR
        )
        score_rect = score.get_rect(center=(center_x, center_y + CLEAR_SCORE_OFFSET_Y))
        screen.blit(score, score_rect)


MENU_ITEMS = ["CONTINUE", "RETRY", "TITLE", "QUIT"]


class PauseScene(Scene):
    def __init__(self, game, play_scene):
        super().__init__(game)
        self.play_scene = play_scene  # 止まっているプレイ画面
        self.selected = 0  # 今選んでいる項目の番号（最初は一番上）
        self.title_font = pygame.font.Font(None, PAUSE_FONT_SIZE)
        self.menu_font = pygame.font.Font(None, MENU_FONT_SIZE)

    def handle_event(self, event):
        if controls.is_pause(event):
            self.game.change_scene(self.play_scene)  # ポーズを閉じて続ける
        elif controls.is_menu_up(event):
            self.selected = (self.selected - 1) % len(MENU_ITEMS)
        elif controls.is_menu_down(event):
            self.selected = (self.selected + 1) % len(MENU_ITEMS)
        elif controls.is_confirm(event):
            self.choose()

    def choose(self):
        item = MENU_ITEMS[self.selected]
        if item == "CONTINUE":
            self.game.change_scene(self.play_scene)
        elif item == "RETRY":
            self.game.change_scene(StageScene(self.game))
        elif item == "TITLE":
            self.game.change_scene(TitleScene(self.game))
        elif item == "QUIT":
            self.game.quit()

    def draw(self, screen):
        self.play_scene.draw(screen)

        overlay = pygame.Surface(screen.get_size())  # 画面と同じ大きさの黒い板
        overlay.set_alpha(PAUSE_OVERLAY_ALPHA)  # 半透明にする
        screen.blit(overlay, (0, 0))

        center_x, center_y = screen.get_rect().center
        title_image = self.title_font.render("PAUSE", True, TITLE_COLOR)
        title_rect = title_image.get_rect(
            center=(center_x, center_y - PAUSE_TITLE_OFFSET_Y)
        )
        screen.blit(title_image, title_rect)

        for i, item in enumerate(MENU_ITEMS):
            if i == self.selected:
                color = MENU_SELECTED_COLOR
            else:
                color = MENU_COLOR
            text_image = self.menu_font.render(item, True, color)
            text_rect = text_image.get_rect(
                center=(center_x, center_y + i * MENU_SPACING)
            )
            screen.blit(text_image, text_rect)


class TitleScene(Scene):
    def __init__(self, game):
        super().__init__(game)
        self.title_font = pygame.font.Font(None, TITLE_FONT_SIZE)
        self.start_font = pygame.font.Font(None, START_FONT_SIZE)

    def handle_event(self, event):
        if controls.is_start(event):
            self.game.change_scene(StageScene(self.game))
        elif controls.is_quit(event):
            self.game.quit()

    def draw(self, screen):
        screen.fill(BG_COLOR)
        center = screen.get_rect().center

        title_image = self.title_font.render(TITLE, True, TITLE_COLOR)
        title_rect = title_image.get_rect(center=center)
        screen.blit(title_image, title_rect)

        start_image = self.start_font.render("PRESS SPACE", True, START_COLOR)
        start_rect = start_image.get_rect(
            center=(center[0], center[1] + START_OFFSET_Y)
        )
        screen.blit(start_image, start_rect)
