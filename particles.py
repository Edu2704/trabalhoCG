"""particles.py: sistema de particulas (desafio grafico extra, reforca R07).

Faiscas ao coletar um pacote, explosao ao colidir e rastro do propulsor.
Todas as particulas reutilizam UM unico quad (um VAO/VBO) e sao desenhadas
com blending aditivo (GL_ONE) para dar sensacao de brilho; o blending normal
e restaurado ao final do desenho. Os numeros de ajuste ficam em config.py.
"""
import math
import random
from OpenGL.GL import *

from game_object import GameObject
import config as cfg

TWO_PI = 2 * math.pi


class _Particle:
    def __init__(self, x, y, vx, vy, life, size, color):
        self.x, self.y = x, y
        self.vx, self.vy = vx, vy
        self.life = self.max_life = life
        self.size = size
        self.color = color

    def advance(self, dt):
        self.vy += cfg.PARTICLE_GRAVITY * dt
        self.x += self.vx * dt
        self.y += self.vy * dt
        self.life -= dt
        return self.life > 0


class ParticleSystem:
    def __init__(self, texture):
        self.quad = GameObject(0, 0, 1, 1, texture)
        self.items = []

    def clear(self):
        self.items = []

    def update(self, dt):
        self.items = [p for p in self.items if p.advance(dt)]

    def burst_collect(self, x, y):
        self._radial(x, y, cfg.COLLECT_BURST, cfg.COLLECT_COLOR, cfg.COLLECT_SPEED, cfg.COLLECT_SIZE)

    def burst_explosion(self, x, y):
        self._radial(x, y, cfg.EXPLOSION_BURST, cfg.EXPLOSION_COLOR, cfg.EXPLOSION_SPEED, cfg.EXPLOSION_SIZE)

    def thrust(self, x, y):
        for _ in range(cfg.THRUST_COUNT):
            vx = -cfg.THRUST_SPEED * random.uniform(0.75, 1.3)
            vy = cfg.THRUST_SPEED * random.uniform(-0.25, 0.25)
            self._add(x, y, vx, vy, cfg.THRUST_LIFE, cfg.THRUST_SIZE, cfg.THRUST_COLOR)

    def _radial(self, x, y, count, color, speed, size):
        for _ in range(count):
            angle = random.uniform(0, TWO_PI)
            s = random.uniform(0.3, 1.0) * speed
            self._add(x, y, math.cos(angle) * s, math.sin(angle) * s, cfg.PARTICLE_LIFE, size, color)

    def _add(self, x, y, vx, vy, life, size, color):
        self.items.append(_Particle(x, y, vx, vy, life * random.uniform(0.6, 1.0),
                                     size * random.uniform(0.7, 1.2), color))

    def draw(self, shader):
        glBlendFunc(GL_SRC_ALPHA, GL_ONE)                     # [OpenGL] blending aditivo
        q = self.quad
        for p in self.items:
            t = p.life / p.max_life
            q.x, q.y = p.x, p.y
            q.w = q.h = p.size * (0.4 + 0.6 * t)
            q.tint = (*p.color, t)
            q.glow = t
            q.draw(shader)
        glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)     # restaura blending normal
