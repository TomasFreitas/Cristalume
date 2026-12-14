"""Fonte pixel art (Pixelify Sans, OFL) renderizada sem suavização e ampliada em número inteiro.

Com tamanho 16 a fonte cai exatamente na grade de pixels; ampliamos por 1x, 2x, 3x...
para o texto ter pixels do mesmo tamanho da arte do jogo.
"""
from pathlib import Path

import pygame

CAMINHO = Path(__file__).resolve().parent.parent / "assets" / "fonte" / "PixelifySans.ttf"
TAMANHO_BASE = 16


class Fonte:
    def __init__(self, escala):
        self.escala = escala
        self.fonte = pygame.font.Font(str(CAMINHO), TAMANHO_BASE)

    def render(self, texto, antialias, cor):
        """Mesma assinatura de pygame.font.Font.render (o 'antialias' é ignorado de propósito)."""
        imagem = self.fonte.render(texto, False, cor)
        return pygame.transform.scale_by(imagem, self.escala) if self.escala != 1 else imagem

    def size(self, texto):
        largura, altura = self.fonte.size(texto)
        return largura * self.escala, altura * self.escala
