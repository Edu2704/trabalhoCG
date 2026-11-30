"""game.py: maquina de estados + laco de atualizacao/renderizacao (R10, R13).

Mecanica: o drone voa livre em 2D, pega caixas com a garra (ESPACO) e as leva
ate um ponto de entrega para pontuar. Os niveis ficam em level.py.
"""
import math
import os
import random
import glfw
from OpenGL.GL import *

import config as cfg
from shader import Shader
from texture import Texture
from game_object import GameObject, ortho, identity
from controls import Controls, START, RESTART, QUIT
from hud import Hud
from particles import ParticleSystem
from audio import Audio
from claw import Claw
from level import LevelManager

ASSETS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets")
WIDTH, HEIGHT = cfg.WINDOW_WIDTH, cfg.WINDOW_HEIGHT        # reexportados p/ main.py

MENU, PLAYING, LEVEL_CLEAR, GAME_OVER, WIN = range(5)


class Game:
    def __init__(self, window):
        self.window = window
        self.controls = Controls(window)
        self.levels = LevelManager()
        self.state = MENU
        self.time = 0.0

        glEnable(GL_BLEND)                                    # [OpenGL] transparencia
        glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)
        glClearColor(*cfg.COLOR_BG)

        self.shader = Shader()                                # R03
        self.projection = ortho(0, WIDTH, 0, HEIGHT)          # R05
        self.view = identity()

        tex = lambda name, **kw: Texture.from_file(os.path.join(ASSETS, name + ".png"), **kw)
        self.tex_box = tex("crate", smooth=False)             # R06
        self.tex_pad = tex("pad")
        self.tex_obstacle = tex("obstacle")

        self.layers = self._build_parallax(tex)
        self.player = self._build_drone(tex)
        self.claw = Claw(tex("prong", smooth=False))
        self.hud = Hud()
        self.particles = ParticleSystem(tex("spark"))
        self.audio = Audio()

        self.boxes, self.pads, self.obstacles = [], [], []
        self.carried = None

    def _build_parallax(self, tex):
        layers = []
        for name, tile, speed in cfg.PARALLAX_LAYERS:
            layer = GameObject(WIDTH / 2, HEIGHT / 2, WIDTH, HEIGHT,
                               tex(name, wrap=GL_REPEAT, smooth=False))
            layer.uv_scale = (WIDTH / tile, HEIGHT / tile)
            layer.tile, layer.speed = tile, speed
            layers.append(layer)
        return layers

    def _build_drone(self, tex):
        drone = GameObject(cfg.DRONE_START_X, HEIGHT / 2, cfg.DRONE_WIDTH, cfg.DRONE_HEIGHT,
                           tex("drone", smooth=False), hitbox=cfg.DRONE_HITBOX)
        drone.uv_scale = (1.0 / cfg.DRONE_FRAMES, 1.0)        # amostra 1 quadro do spritesheet
        return drone

    # ---------- ciclo de vida da partida ----------
    def reset(self):                                          # R14: reinicio completo
        self.levels.reset()
        self.lives = cfg.START_LIVES
        self.score = 0
        self._load_level()

    def _load_level(self):
        self._clear_entities()
        data = self.levels.data
        self.boxes = [self._make_box(x, y) for x, y in data["boxes"]]
        self.pads = [self._make_pad(x, y) for x, y in data["pads"]]
        self.to_deliver = len(self.boxes)
        self.obstacle_interval = data["obstacle_interval"]
        self.spawn_obs_t = self.obstacle_interval
        self.invuln = 0.0
        self.carried = None
        self.player.x, self.player.y = cfg.DRONE_START_X, HEIGHT / 2
        self.player.angle = 0.0

    def _clear_entities(self):
        for e in self.boxes + self.pads + self.obstacles:
            e.destroy()
        if self.carried:
            self.carried.destroy()
        self.boxes, self.pads, self.obstacles, self.carried = [], [], [], None
        self.particles.clear()

    def _make_box(self, x, y):
        return GameObject(x, y, cfg.BOX_SIZE, cfg.BOX_SIZE, self.tex_box)

    def _make_pad(self, x, y):
        return GameObject(x, y, cfg.PAD_SIZE, cfg.PAD_SIZE, self.tex_pad)

    def on_key(self, key, action):
        act = self.controls.action_for(key, action)
        if act == QUIT:
            glfw.set_window_should_close(self.window, True)
        elif act == START and self.state == MENU:             # R08
            self._begin_play()
        elif act == START and self.state == PLAYING:
            self._grab_or_deliver()
        elif act == RESTART and self.state in (GAME_OVER, WIN):
            self._begin_play()

    def _begin_play(self):
        self.reset()
        self.state = PLAYING
        self.audio.play("start")

    # ---------- atualizacao ----------
    def update(self, dt):
        self.time += dt
        self._scroll_parallax(dt)
        if self.state == MENU:
            self._menu_hover()
            return
        if self.state == LEVEL_CLEAR:
            self._advance_after_pause(dt)
            return
        if self.state != PLAYING:
            self.particles.update(dt)
            return
        self._update_player(dt)
        self._update_scene(dt)
        self.particles.update(dt)
        self._collisions()

    def _scroll_parallax(self, dt):                           # R07 + parallax
        if self.state == MENU:
            boost = cfg.PARALLAX_MENU_BOOST
        elif self.state == PLAYING and self.controls.boosting():
            boost = cfg.BOOST_FACTOR
        else:
            boost = 1.0
        for layer in self.layers:
            u, v = layer.uv_offset
            layer.uv_offset = ((u + layer.speed * boost * dt / layer.tile) % 1.0, v)

    def _menu_hover(self):
        self.player.x = WIDTH / 2
        self.player.y = self._pulse(HEIGHT / 2 - cfg.MENU_HOVER_DROP, cfg.MENU_HOVER_AMP, cfg.MENU_HOVER_RATE)
        self._animate_drone()

    def _pulse(self, base, amp, rate):
        return base + amp * math.sin(self.time * rate)

    def _advance_after_pause(self, dt):
        self.particles.update(dt)
        self.clear_t -= dt
        if self.clear_t <= 0:
            self.levels.advance()
            self._load_level()
            self.state = PLAYING

    def _animate_drone(self):                                 # R07: spritesheet do propulsor
        frame = int(self.time * cfg.DRONE_ANIM_FPS) % cfg.DRONE_FRAMES
        self.player.uv_offset = (frame / cfg.DRONE_FRAMES, 0.0)

    def _update_player(self, dt):
        p = self.player
        ax, ay = self.controls.horizontal_axis(), self.controls.vertical_axis()   # R09
        speed = cfg.DRONE_SPEED * (cfg.BOOST_FACTOR if self.controls.boosting() else 1.0)
        p.x = max(p.w / 2, min(WIDTH - p.w / 2, p.x + ax * speed * dt))            # R10: limites
        p.y = max(p.h / 2, min(HEIGHT - p.h / 2, p.y + ay * speed * dt))
        p.angle += (ay * cfg.DRONE_TILT_MAX - p.angle) * min(1.0, cfg.DRONE_TILT_SMOOTH * dt)  # R04
        self._animate_drone()
        self.claw.update(dt, grabbing=self.carried is not None)
        if self.carried:
            self.carried.x, self.carried.y = self.claw.tip(p)
        self.particles.thrust(p.x - p.w / 2, p.y)
        self._update_invuln(dt)

    def _update_invuln(self, dt):
        p = self.player
        if self.invuln <= 0:
            p.tint, p.glow = (1, 1, 1, 1), 0.0
            return
        self.invuln -= dt
        blink = self._pulse(0.5, 0.5, cfg.DRONE_DAMAGE_BLINK_RATE)
        channel = cfg.DRONE_DAMAGE_MIN + (1 - cfg.DRONE_DAMAGE_MIN) * blink
        p.tint = (1.0, channel, channel, 1.0)                 # R03: vermelho pulsante ao sofrer dano
        p.glow = cfg.DRONE_DAMAGE_GLOW * blink

    def _update_scene(self, dt):
        box_glow = self._pulse(cfg.BOX_GLOW_BASE, cfg.BOX_GLOW_AMP, cfg.BOX_PULSE_RATE)
        for b in self.boxes:
            b.glow = box_glow                                 # R04/R07: brilho pulsante (visibilidade)
        pad_glow = self._pulse(cfg.PAD_GLOW_BASE, cfg.PAD_GLOW_AMP, cfg.PAD_PULSE_RATE)
        for pad in self.pads:
            pad.glow = pad_glow
        self._update_obstacles(dt)

    def _update_obstacles(self, dt):
        if self.obstacle_interval > 0:
            self.spawn_obs_t -= dt
            if self.spawn_obs_t <= 0:
                self._spawn_obstacle()
        for o in self.obstacles:
            o.move(dt)
            o.angle += cfg.OBSTACLE_SPIN * dt                 # R04: rotacao
        for o in [o for o in self.obstacles if o.x < cfg.DESPAWN_X]:
            o.destroy()
            self.obstacles.remove(o)

    def _spawn_obstacle(self):
        y = random.uniform(cfg.SPAWN_Y_MARGIN, HEIGHT - cfg.SPAWN_Y_MARGIN)
        o = GameObject(WIDTH + cfg.SPAWN_X_MARGIN, y, cfg.OBSTACLE_SIZE, cfg.OBSTACLE_SIZE,
                       self.tex_obstacle, hitbox=cfg.OBSTACLE_HITBOX)
        o.vx = -random.uniform(cfg.OBSTACLE_SPEED_MIN, cfg.OBSTACLE_SPEED_MAX)
        self.obstacles.append(o)
        self.spawn_obs_t = self.obstacle_interval

    # ---------- garra: pegar / entregar (R11) ----------
    def _grab_or_deliver(self):
        if self.carried is None:
            self._try_grab()
        else:
            self._try_deliver_or_drop()

    def _try_grab(self):
        tip = self.claw.tip(self.player)
        box = self._nearest(self.boxes, tip, cfg.CLAW_GRAB_RANGE)
        if box:
            self.boxes.remove(box)
            self.carried = box
            self.audio.play("start")

    def _try_deliver_or_drop(self):
        if self._nearest(self.pads, self.claw.tip(self.player), cfg.PAD_RANGE):
            self._deliver()
        else:
            self.boxes.append(self.carried)                   # solta a caixa onde está
            self.carried = None

    def _deliver(self):
        self.particles.burst_collect(*self.claw.tip(self.player))
        self.audio.play("collect")
        self.score += cfg.SCORE_PER_DELIVERY
        self.carried.destroy()
        self.carried = None
        self.to_deliver -= 1
        if self.to_deliver <= 0:
            self._complete_level()

    def _complete_level(self):
        self.audio.play("win")
        if self.levels.is_last:
            self.state = WIN                                  # R13: vitoria
        else:
            self.state = LEVEL_CLEAR
            self.clear_t = cfg.LEVEL_CLEAR_PAUSE

    @staticmethod
    def _nearest(entities, point, reach):
        px, py = point
        near = [e for e in entities if math.hypot(e.x - px, e.y - py) <= reach]
        return min(near, key=lambda e: math.hypot(e.x - px, e.y - py), default=None)

    def _collisions(self):                                    # R11
        if self.invuln > 0:
            return
        for o in list(self.obstacles):
            if self.player.collides(o):
                self._take_hit(o)
                break

    def _take_hit(self, obstacle):
        self.lives -= 1
        self.invuln = cfg.INVULN_SECONDS
        self.particles.burst_explosion(obstacle.x, obstacle.y)
        self.audio.play("hit")
        obstacle.destroy()
        self.obstacles.remove(obstacle)
        if self.lives <= 0:
            self.state = GAME_OVER                            # R13: derrota
            self.audio.play("lose")

    # ---------- renderizacao ----------
    def render(self, fb_w, fb_h):
        glViewport(0, 0, fb_w, fb_h)
        glClear(GL_COLOR_BUFFER_BIT)
        self.shader.use()
        self.shader.set_mat4("uProjection", self.projection)
        self.shader.set_mat4("uView", self.view)
        self.shader.set_int("uTex", 0)

        for layer in self.layers:                             # parallax: do fundo para a frente
            layer.draw(self.shader)
        for pad in self.pads:
            pad.draw(self.shader)
        for b in self.boxes:
            b.draw(self.shader)
        for o in self.obstacles:
            o.draw(self.shader)
        self.player.draw(self.shader)
        if self.carried:
            self.carried.draw(self.shader)
        self.claw.draw(self.shader, self.player)
        self.particles.draw(self.shader)
        self._render_hud()

    def _render_hud(self):
        if self.state == MENU:
            self._menu_screen()
            return
        self._status_bar()
        if self.state == PLAYING:
            self._hints()
        elif self.state == LEVEL_CLEAR:
            self._text("NÍVEL CONCLUÍDO", cfg.FONT_WIN, WIDTH / 2, 320, cfg.TEXT_WIN)
        elif self.state == GAME_OVER:
            self._end_screen("GAME OVER", cfg.FONT_GAMEOVER, cfg.TEXT_LOSE)
        elif self.state == WIN:
            self._end_screen("VITÓRIA! Entregas concluídas", cfg.FONT_WIN, cfg.TEXT_WIN)

    def _text(self, content, size, x, y, color):
        self.hud.text(self.shader, content, size, x, y, color)

    def _menu_screen(self):
        cx = WIDTH / 2
        self._text(cfg.GAME_TITLE, cfg.FONT_TITLE, cx, 480, cfg.TEXT_TITLE)
        self._text(cfg.GAME_SUBTITLE, cfg.FONT_SUBTITLE, cx, 425, cfg.TEXT_WHITE)
        self._text(cfg.TEAM, cfg.FONT_SMALL, cx, 160, cfg.TEXT_TEAM)
        self._text("Pressione ESPAÇO para Iniciar", cfg.FONT_SUBTITLE, cx, 100, cfg.TEXT_PROMPT)

    def _status_bar(self):
        self._text(f"Pontos: {self.score}", cfg.FONT_HUD, 90, HEIGHT - 25, cfg.TEXT_WHITE)
        self._text(f"Vidas: {max(self.lives, 0)}", cfg.FONT_HUD, WIDTH - 70, HEIGHT - 25, cfg.TEXT_LIVES)
        self._text(f"{self.levels.data['name']}  ·  Entregar: {self.to_deliver}",
                   cfg.FONT_SMALL, WIDTH / 2, HEIGHT - 24, cfg.TEXT_LEVEL)

    def _hints(self):
        for i, line in enumerate(self.levels.data["hints"]):
            self._text(line, cfg.FONT_SMALL, WIDTH / 2, 70 - i * 26, cfg.TEXT_HINT)

    def _end_screen(self, title, size, color):
        self._text(title, size, WIDTH / 2, 330, color)
        self._text("Pressione R para reiniciar", cfg.FONT_SUBTITLE, WIDTH / 2, 270, cfg.TEXT_WHITE)
