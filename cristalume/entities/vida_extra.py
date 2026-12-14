"""Coração de vida extra: +1 vida ao coletar (até VIDAS_MAXIMAS)."""
import math

import pygame

from ..settings import *


class VidaExtra(pygame.sprite.Sprite):
    TAMANHO = 28

    def __init__(self, col, linha, assets):
        super().__init__()
        self.assets = assets
        self.rect = pygame.Rect(0, 0, self.TAMANHO, self.TAMANHO)
        self.rect.center = (col * TILE + TILE // 2, linha * TILE + TILE // 2)
        self.fase = col * 0.9

    def desenhar(self, tela, camera_x, offset_y, tempo):
        flutuar = math.sin(tempo * 3 + self.fase) * 5
        centro = (self.rect.centerx - camera_x, self.rect.centery + offset_y + flutuar)
        brilho = self.assets.brilho_cristal
        tela.blit(brilho, brilho.get_rect(center=centro))
        escala = 1 + 0.06 * math.sin(tempo * 6 + self.fase)  # bate como um coração
        imagem = self.assets.vida_extra
        if escala != 1:
            imagem = pygame.transform.scale_by(imagem, escala)
        tela.blit(imagem, imagem.get_rect(center=centro))
