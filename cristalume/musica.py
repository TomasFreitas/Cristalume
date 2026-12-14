"""Trilha sonora: toca um .wav em loop por vez, com fade, e permite silenciar (tecla M)."""
import sys
from pathlib import Path

import pygame

PASTA = Path(__file__).resolve().parent.parent / "assets" / "musica"
EXTENSAO = "ogg" if sys.platform == "emscripten" else "wav"  # navegador não toca .wav
VOLUME = 0.35  # baixo o bastante para os efeitos sonoros continuarem audíveis


class Musica:
    def __init__(self):
        self.disponivel = pygame.mixer.get_init() is not None
        self.atual = None
        self.ligada = True

    def tocar(self, nome):
        """Toca a faixa em loop. Se já é a que está tocando, não reinicia."""
        if nome == self.atual or not self.disponivel:
            return
        self.atual = nome
        pygame.mixer.music.load(str(PASTA / f"{nome}.{EXTENSAO}"))
        pygame.mixer.music.set_volume(VOLUME if self.ligada else 0.0)
        pygame.mixer.music.play(-1, fade_ms=700)

    def parar(self, fade_ms=400):
        self.atual = None
        if self.disponivel:
            pygame.mixer.music.fadeout(fade_ms)

    def alternar(self):
        self.ligada = not self.ligada
        if self.disponivel:
            pygame.mixer.music.set_volume(VOLUME if self.ligada else 0.0)
