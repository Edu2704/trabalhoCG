"""claw.py: garra do drone — transformações hierárquicas (desafio adicional).

Duas hastes presas ao drone; cada haste gira em torno do próprio pivô (o topo),
abrindo quando vazia e fechando quando carrega uma caixa. A matriz de cada haste é
Model(drone) · local(pivô · giro · haste), então a garra herda posição e inclinação
do drone — é a relação hierárquica pai→filho.
"""
from game_object import GameObject, translate, rotate_z, scale
import config as cfg


class Claw:
    def __init__(self, texture):
        self.prong = GameObject(0, 0, 1, 1, texture)
        self.closed = 0.0              # 0 = aberta, 1 = fechada (animado)

    def update(self, dt, grabbing):
        target = 1.0 if grabbing else 0.0
        self.closed += (target - self.closed) * min(1.0, cfg.CLAW_ANIM_SPEED * dt)

    def tip(self, drone):
        """Ponta da garra, onde a caixa é pega/carregada."""
        return drone.x, drone.y - cfg.CLAW_MOUNT_Y - cfg.CLAW_PRONG_H

    def draw(self, shader, drone):
        base = translate(drone.x, drone.y - cfg.CLAW_MOUNT_Y) @ rotate_z(drone.angle)
        open_angle = cfg.CLAW_OPEN_ANGLE * (1 - self.closed)
        for side in (-1, 1):
            local = (translate(side * cfg.CLAW_SPREAD, 0)
                     @ rotate_z(-side * open_angle)
                     @ translate(0, -cfg.CLAW_PRONG_H / 2)
                     @ scale(cfg.CLAW_PRONG_W, cfg.CLAW_PRONG_H))
            self.prong.draw_with(shader, base @ local, cfg.CLAW_GLOW)
