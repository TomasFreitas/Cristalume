"""Espinho: obstáculo que tira uma vida ao toque."""
import pygame

from ..settings import *


class Espinho(pygame.sprite.Sprite):
    def __init__(self, col, linha):
        super().__init__()
        # hitbox menor que o tile para o dano ser justo
        self.rect = pygame.Rect(col * TILE + 6, linha * TILE + TILE - 26, TILE - 12, 26)
