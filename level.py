"""level.py: layout e progressão dos níveis (carga + pontos de entrega).

Cada nível é um dicionário com dados puros (posições em coordenadas do mundo
800x600). Adicionar um nível é acrescentar um item em LEVELS — nada de código.
"""

LEVELS = [
    {
        "name": "TUTORIAL",
        "boxes": [(260, 180), (260, 420)],
        "pads": [(640, 300)],
        "obstacle_interval": 0.0,                 # 0 = sem obstáculos
        "hints": [
            "WASD / setas: voar  ·  SHIFT: acelerar",
            "ESPACO perto da caixa: pegar com a garra",
            "Leve a caixa ao ponto de entrega e aperte ESPACO",
        ],
    },
    {
        "name": "NIVEL 1",
        "boxes": [(180, 150), (180, 450), (430, 300), (650, 160)],
        "pads": [(690, 470), (110, 300)],
        "obstacle_interval": 1.3,                 # s entre obstáculos
        "hints": [],
    },
]


class LevelManager:
    def __init__(self):
        self.index = 0

    @property
    def data(self):
        return LEVELS[self.index]

    @property
    def is_last(self):
        return self.index >= len(LEVELS) - 1

    def reset(self):
        self.index = 0

    def advance(self):
        self.index += 1
