"""audio.py: efeitos sonoros gerados por código (síntese), tocados via pygame.mixer.

Nenhum som vem de arquivo externo: cada efeito é uma onda sintetizada com numpy
(seno/quadrada/ruído + envelope de decaimento), igual ao que texture.py faz com
as imagens. pygame é usada APENAS para reprodução (pygame.mixer) — não é motor de
jogo; a janela e a renderização continuam em GLFW + OpenGL. Sem a biblioteca, o
jogo roda em silêncio: o áudio nunca é dependência obrigatória da renderização.

No Windows forçamos o driver DirectSound: o padrão (WASAPI/MME) abre o dispositivo
de forma lenta/instável nesta máquina (chegou a travar ~15-30 s na 1a reprodução).
"""
import os
import sys
import numpy as np
import config as cfg

SAMPLE_RATE = 44100

os.environ.setdefault("PYGAME_HIDE_SUPPORT_PROMPT", "1")
if sys.platform == "win32":
    os.environ.setdefault("SDL_AUDIODRIVER", "directsound")

try:
    import pygame
    try:
        pygame.mixer.init(frequency=SAMPLE_RATE, size=-16, channels=1)
    except Exception:
        os.environ.pop("SDL_AUDIODRIVER", None)            # deixa o SDL escolher o driver
        pygame.mixer.init(frequency=SAMPLE_RATE, size=-16, channels=1)
except Exception:
    pygame = None


def _tone(freq, dur, wave="sine", decay=6.0):
    t = np.linspace(0, dur, int(SAMPLE_RATE * dur), endpoint=False)
    if wave == "square":
        w = np.sign(np.sin(2 * np.pi * freq * t))
    elif wave == "noise":
        w = np.random.uniform(-1, 1, t.size)
    else:
        w = np.sin(2 * np.pi * freq * t)
    return w * np.exp(-decay * t)


def _pcm16(signal, volume):
    peak = np.max(np.abs(signal)) or 1.0
    return np.ascontiguousarray(signal / peak * volume * 32767, dtype=np.int16)


def _collect():                                           # blip curto subindo (coleta)
    return np.concatenate([_tone(880, 0.06), _tone(1320, 0.10)])


def _hit():                                               # ruído + grave (dano/explosão)
    return _tone(90, 0.22, "noise", decay=10) + _tone(70, 0.22, "square", decay=12)


def _lose():                                              # sequência descendente (derrota)
    return np.concatenate([_tone(f, 0.18, "square", decay=4) for f in (440, 330, 247)])


def _win():                                               # arpejo maior ascendente (vitória)
    return np.concatenate([_tone(f, 0.12) for f in (523, 659, 784)] + [_tone(1046, 0.35, decay=3)])


def _start():                                             # confirmação (iniciar/reiniciar)
    return np.concatenate([_tone(660, 0.07, "square"), _tone(990, 0.09, "square")])


_RECIPES = {"collect": _collect, "hit": _hit, "lose": _lose, "win": _win, "start": _start}


class Audio:
    def __init__(self):
        self.sounds = {}
        self.enabled = pygame is not None and cfg.SOUND_ON
        if pygame is None:
            print("[audio] som desativado - instale com: pip install pygame")
        if self.enabled:
            self._build()

    def _build(self):
        try:
            for name, recipe in _RECIPES.items():
                self.sounds[name] = pygame.mixer.Sound(buffer=_pcm16(recipe(), cfg.MASTER_VOLUME))
        except Exception:
            self.enabled = False

    def play(self, name):
        if not self.enabled:
            return
        try:
            self.sounds[name].play()                       # não bloqueia; mixa em canal proprio
        except Exception:
            self.enabled = False
