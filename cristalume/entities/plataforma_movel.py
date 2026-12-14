"""Plataforma móvel: vai e volta em linha reta e carrega o jogador em cima."""
import pygame

from ..settings import *
from .bloco import Bloco


class PlataformaMovel(Bloco):
    def __init__(self, col, linha, largura_tiles, eixo, alcance, assets):
        """eixo 'x': anda para a direita a partir da posição inicial.
        eixo 'y': sobe a partir da posição inicial. alcance em px."""
        super().__init__((col * TILE, linha * TILE, largura_tiles * TILE, ALTURA_PLATAFORMA), unilateral=True)
        self.eixo = eixo
        self.imagem = assets.criar_plataforma(largura_tiles * TILE, movel=True)
        self.inicio = pygame.Vector2(self.rect.topleft)
        self.alcance = alcance
        self.progresso = 0.0       # 0..alcance
        self.sentido = 1
        self.dx = self.dy = 0      # quanto andou no último update (para carregar o jogador)

    def update(self, dt):
        antes = self.rect.topleft
        self.progresso += self.sentido * VELOCIDADE_PLATAFORMA * dt
        if self.progresso >= self.alcance or self.progresso <= 0:
            self.progresso = max(0.0, min(self.progresso, self.alcance))
            self.sentido *= -1
        if self.eixo == "x":
            self.rect.x = round(self.inicio.x + self.progresso)
        else:
            self.rect.y = round(self.inicio.y - self.progresso)
        self.dx, self.dy = self.rect.x - antes[0], self.rect.y - antes[1]

    def desenhar(self, tela, camera_x, offset_y):
        tela.blit(self.imagem, (self.rect.x - camera_x, self.rect.y + offset_y))
