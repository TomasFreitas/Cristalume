"""Cristal coletável."""
import math

import pygame

from ..settings import *


class Cristal(pygame.sprite.Sprite):
    TAMANHO = 28

    def __init__(self, col, linha, assets):
        super().__init__()
        self.assets = assets
        self.rect = pygame.Rect(0, 0, self.TAMANHO, self.TAMANHO)
        self.rect.center = (col * TILE + TILE // 2, linha * TILE + TILE // 2)
        self.fase = col * 0.7  # evita todos flutuarem em sincronia

    def desenhar(self, tela, camera_x, offset_y, tempo):
        flutuar = math.sin(tempo * 3 + self.fase) * 5
        centro = (self.rect.centerx - camera_x, self.rect.centery + offset_y + flutuar)
        brilho = self.assets.brilho_cristal
        tela.blit(brilho, brilho.get_rect(center=centro))
        tela.blit(self.assets.cristal, self.assets.cristal.get_rect(center=centro))
