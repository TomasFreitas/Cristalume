"""Portal de saída em pixel art. Só ativa depois de coletar diamantes suficientes.

É desenhado numa Surface pequena (resolução da arte) e ampliado com
ESCALA_MUNDO, o que mantém o traço fino igual ao da personagem.
"""
import math

import pygame

from ..settings import *

LARGURA_ARTE, ALTURA_ARTE = TILE // ESCALA_MUNDO, 2 * TILE // ESCALA_MUNDO  # 24 x 48

CONTORNO = (70, 30, 110)
PEDRA = (200, 180, 235)
PEDRA_SOMBRA = (160, 135, 205)
PEDRA_INATIVA = (190, 185, 200)
PEDRA_SOMBRA_INATIVA = (150, 145, 165)
FUNDO_ATIVO = (70, 40, 140)
ANEL_A = (190, 100, 255)
ANEL_B = (255, 190, 245)
FUNDO_INATIVO = (75, 70, 95)
ANEL_INATIVO = (95, 90, 115)


def _forma_arco(surface, cor, inset):
    """Preenche a silhueta do arco (meia elipse em cima, retângulo embaixo)."""
    x0, x1 = inset, LARGURA_ARTE - inset
    largura = x1 - x0
    pygame.draw.ellipse(surface, cor, (x0, inset, largura, 2 * (LARGURA_ARTE // 2)))
    pygame.draw.rect(surface, cor, (x0, LARGURA_ARTE // 2 + inset, largura, ALTURA_ARTE - LARGURA_ARTE // 2 - inset))


class Portal(pygame.sprite.Sprite):
    def __init__(self, col, linha):
        super().__init__()
        self.rect = pygame.Rect(col * TILE, (linha - 1) * TILE, TILE, TILE * 2)
        self.ativo = False

    def desenhar(self, tela, camera_x, offset_y, tempo):
        arte = pygame.Surface((LARGURA_ARTE, ALTURA_ARTE), pygame.SRCALPHA)
        # moldura de pedra com contorno de 1 px
        _forma_arco(arte, CONTORNO, 0)
        _forma_arco(arte, PEDRA if self.ativo else PEDRA_INATIVA, 1)
        pygame.draw.rect(arte, PEDRA_SOMBRA if self.ativo else PEDRA_SOMBRA_INATIVA,
                         (LARGURA_ARTE - 5, LARGURA_ARTE // 2, 4, ALTURA_ARTE - LARGURA_ARTE // 2 - 1))
        # abertura: contorno + túnel de anéis que avançam
        _forma_arco(arte, CONTORNO, 4)
        interior = pygame.Surface((LARGURA_ARTE, ALTURA_ARTE), pygame.SRCALPHA)
        interior.fill(FUNDO_ATIVO if self.ativo else FUNDO_INATIVO)
        centro = (LARGURA_ARTE // 2, ALTURA_ARTE // 2 + 2)
        fase = int(tempo * 8) if self.ativo else 0
        for k in range(8, 0, -1):
            raio = k * 3 - (fase % 3)
            cor = (ANEL_A if (k + fase // 3) % 2 else ANEL_B) if self.ativo else ANEL_INATIVO
            if k % 2 or self.ativo:
                pygame.draw.ellipse(interior, cor, (centro[0] - raio // 2, centro[1] - raio, raio, raio * 2))
        mascara = pygame.Surface((LARGURA_ARTE, ALTURA_ARTE), pygame.SRCALPHA)
        _forma_arco(mascara, (255, 255, 255, 255), 5)
        interior.blit(mascara, (0, 0), special_flags=pygame.BLEND_RGBA_MIN)  # recorta no formato da abertura
        arte.blit(interior, (0, 0))
        if self.ativo:  # faíscas girando
            for i in range(4):
                ang = tempo * 3 + i * math.pi / 2
                px = int(centro[0] + math.cos(ang) * 5)
                py = int(centro[1] + math.sin(ang) * 12)
                arte.set_at((px, py), (255, 255, 255, 255))
        imagem = pygame.transform.scale_by(arte, ESCALA_MUNDO)
        tela.blit(imagem, (self.rect.x - camera_x, self.rect.y + offset_y))
