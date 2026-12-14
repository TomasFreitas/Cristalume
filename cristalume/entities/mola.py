"""Cogumelo-mola: lança o jogador para o alto quando ele cai em cima.

Animação: respira parado (leve vai-e-vem de escala) e, ao ser pisado,
amassa, estica e volta ao normal.
"""
import math

import pygame

from ..settings import *


class Mola(pygame.sprite.Sprite):
    DURACAO_QUICADA = 0.45
    ALTURA_HITBOX = 32

    def __init__(self, col, linha, assets):
        super().__init__()
        self.assets = assets
        self.rect = pygame.Rect(0, 0, assets.mola.get_width() - 12, self.ALTURA_HITBOX)
        self.rect.midbottom = (col * TILE + TILE // 2, (linha + 1) * TILE)
        self.fase = col * 0.8
        self.tempo = 0.0
        self.desde_quicada = None  # segundos desde que foi pisada (None = em repouso)

    def acionar(self):
        self.desde_quicada = 0.0

    def update(self, dt):
        self.tempo += dt
        if self.desde_quicada is not None:
            self.desde_quicada += dt
            if self.desde_quicada >= self.DURACAO_QUICADA:
                self.desde_quicada = None

    def _escala(self):
        """(largura, altura) relativas: respiração em repouso; amassar -> esticar -> assentar ao quicar."""
        if self.desde_quicada is None:
            respiro = math.sin(self.tempo * 3 + self.fase) * 0.035
            return 1 - respiro * 0.5, 1 + respiro
        t = self.desde_quicada / self.DURACAO_QUICADA
        if t < 0.2:        # amassa
            k = t / 0.2
            return 1 + 0.18 * k, 1 - 0.38 * k
        if t < 0.55:       # estica para cima
            k = (t - 0.2) / 0.35
            return 1.18 - 0.30 * k, 0.62 + 0.58 * k
        k = (t - 0.55) / 0.45  # assenta
        return 0.88 + 0.12 * k, 1.2 - 0.2 * k

    def desenhar(self, tela, camera_x, offset_y):
        base = self.assets.mola
        largura, altura = self._escala()
        tamanho = (round(base.get_width() * largura), round(base.get_height() * altura))
        imagem = pygame.transform.scale(base, tamanho)
        tela.blit(imagem, imagem.get_rect(midbottom=(self.rect.centerx - camera_x, self.rect.bottom + offset_y)))
