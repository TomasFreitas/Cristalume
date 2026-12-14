"""Logo animado "CRISTALUME": letras em pixel art com degradê rosa, contorno e sombra.

Cada letra é pré-renderizada uma vez. Em cada frame as letras balançam em onda e
um brilho percorre o nome da esquerda para a direita.
"""
import math

import pygame

from .fonte import CAMINHO, TAMANHO_BASE

TEXTO = "CRISTALUME"
ESCALA = 5            # cada pixel da fonte vira 5x5 px na tela
ESPACO = 6            # espaço extra entre letras (px)
CONTORNO = 5          # espessura do contorno (px)
MARGEM = CONTORNO + 10

COR_CONTORNO = (110, 35, 95)
COR_SOMBRA = (170, 60, 125)
GRADIENTE = [(255, 240, 248), (255, 150, 205), (232, 74, 154)]  # topo -> meio -> base


def _cor_do_degrade(t):
    """Interpola o degradê de 3 cores (t entre 0 e 1)."""
    if t < 0.5:
        a, b, k = GRADIENTE[0], GRADIENTE[1], t / 0.5
    else:
        a, b, k = GRADIENTE[1], GRADIENTE[2], (t - 0.5) / 0.5
    return tuple(int(a[i] + (b[i] - a[i]) * k) for i in range(3))


class Logo:
    def __init__(self):
        fonte = pygame.font.Font(str(CAMINHO), TAMANHO_BASE)
        self.letras = []   # (superfície normal, superfície com brilho)
        self.posicoes = []
        x = 0
        for letra in TEXTO:
            # máscara com transparência de verdade (a fonte sem suavização vem com cor-chave)
            silhueta = pygame.mask.from_surface(fonte.render(letra, False, (255, 255, 255)))
            pequena = silhueta.to_surface(setcolor=(255, 255, 255, 255), unsetcolor=(0, 0, 0, 0))
            mascara = pygame.transform.scale_by(pequena, ESCALA)
            normal = self._montar_letra(mascara)
            brilho = normal.copy()
            brilho.fill((90, 90, 90, 0), special_flags=pygame.BLEND_RGB_ADD)
            self.letras.append((normal, brilho))
            self.posicoes.append(x)
            x += mascara.get_width() + ESPACO
        self.largura = x - ESPACO + 2 * MARGEM
        self.altura = self.letras[0][0].get_height()

    @staticmethod
    def _montar_letra(mascara):
        """Sombra + contorno + preenchimento em degradê, tudo a partir da silhueta da letra."""
        w, h = mascara.get_size()
        tela = pygame.Surface((w + 2 * MARGEM, h + 2 * MARGEM + 8), pygame.SRCALPHA)
        contorno = pygame.Surface(mascara.get_size(), pygame.SRCALPHA)
        contorno.fill((*COR_CONTORNO, 255))
        contorno.blit(mascara, (0, 0), special_flags=pygame.BLEND_RGBA_MIN)
        sombra = pygame.Surface(mascara.get_size(), pygame.SRCALPHA)
        sombra.fill((*COR_SOMBRA, 255))
        sombra.blit(mascara, (0, 0), special_flags=pygame.BLEND_RGBA_MIN)
        for dx in range(-CONTORNO, CONTORNO + 1):
            for dy in range(-CONTORNO, CONTORNO + 1):
                if dx * dx + dy * dy <= CONTORNO * CONTORNO:
                    tela.blit(sombra, (MARGEM + dx, MARGEM + dy + 8))   # sombra projetada para baixo
        for dx in range(-CONTORNO, CONTORNO + 1):
            for dy in range(-CONTORNO, CONTORNO + 1):
                if dx * dx + dy * dy <= CONTORNO * CONTORNO:
                    tela.blit(contorno, (MARGEM + dx, MARGEM + dy))
        preenchimento = pygame.Surface(mascara.get_size(), pygame.SRCALPHA)
        for y in range(h):
            pygame.draw.line(preenchimento, _cor_do_degrade(y / max(1, h - 1)), (0, y), (w, y))
        preenchimento.blit(mascara, (0, 0), special_flags=pygame.BLEND_RGBA_MIN)
        tela.blit(preenchimento, (MARGEM, MARGEM))
        return tela

    def desenhar(self, tela, centro, tempo):
        x0 = centro[0] - self.largura // 2 + MARGEM
        n = len(self.letras)
        passo = int(tempo * 7) % (n + 10)   # posição do brilho que percorre o nome
        for i, (normal, brilho) in enumerate(self.letras):
            y = centro[1] - self.altura // 2 + math.sin(tempo * 3 - i * 0.55) * 6
            imagem = brilho if passo - 1 <= i <= passo else normal
            tela.blit(imagem, (x0 + self.posicoes[i] - MARGEM, y))
