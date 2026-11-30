"""hud.py: desenho de texto na tela (R08 tela inicial, R12 pontuacao/vidas).

Cada string vira uma textura (Pillow) uma unica vez e fica em cache, para nao
recriar a textura a cada frame; todas sao desenhadas reutilizando um unico quad.
"""
from texture import Texture
from game_object import GameObject

_CACHE_LIMIT = 150


class Hud:
    def __init__(self):
        self.quad = GameObject(0, 0, 1, 1)
        self._cache = {}

    def text(self, shader, content, size, x, y, color):
        tex = self._texture(content, size, color)
        q = self.quad
        q.texture, q.x, q.y, q.w, q.h = tex, x, y, tex.width, tex.height
        q.draw(shader)

    def _texture(self, content, size, color):
        key = (content, size, color)
        if key not in self._cache:
            if len(self._cache) > _CACHE_LIMIT:
                self._evict_all()
            self._cache[key] = Texture.from_text(content, size, color)
        return self._cache[key]

    def _evict_all(self):
        for tex in self._cache.values():
            tex.delete()
        self._cache = {}
