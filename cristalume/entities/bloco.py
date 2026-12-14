"""Blocos sólidos do cenário (chão e plataformas). Só têm hitbox; o visual
é pré-renderizado na camada estática da fase.

unilateral=True: plataforma que se atravessa por baixo e pela lateral; só segura
quem cai em cima dela (como nos jogos de plataforma clássicos).
"""
import pygame


class Bloco(pygame.sprite.Sprite):
    def __init__(self, rect, unilateral=False):
        super().__init__()
        self.rect = pygame.Rect(rect)
        self.unilateral = unilateral
