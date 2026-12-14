"""Altar do Cristal: objetivo final do jogo (última fase).

Um grande cristal flutua sobre um pedestal. Ao redor dele giram marcadores, um por
diamante exigido: os já coletados brilham, os que faltam são pontinhos apagados.
Ao chegar com diamantes suficientes, os diamantes do jogador voam até o cristal, ele
acende, e um feixe de luz sobe aos céus com anéis de energia e um clarão.
"""
import math

import pygame

from ..settings import *

LARGURA_ARTE, ALTURA_ARTE = 48, 64

CONTORNO = (70, 30, 110)
PEDRA, PEDRA_SOMBRA, PEDRA_LUZ = (200, 180, 235), (160, 135, 205), (238, 224, 255)

CRISTAL_ATIVO = {"contorno": (140, 25, 95), "claro": (255, 150, 205), "escuro": (225, 60, 140), "brilho": (255, 236, 246)}
CRISTAL_APAGADO = {"contorno": (80, 70, 105), "claro": (190, 180, 210), "escuro": (140, 130, 165), "brilho": (225, 220, 238)}

CENTRO_CRISTAL = (24, 22)   # em px de arte, dentro da superfície do altar
TEMPO_VOO = 1.2             # os diamantes chegam ao cristal
TEMPO_FEIXE = 1.2           # o feixe e os anéis começam aqui
DURACAO = 3.8


def _contorno_e_preenchimento(arte, pontos, cor_contorno, cor, encolher=0.8):
    pygame.draw.polygon(arte, cor_contorno, pontos)
    cx = sum(p[0] for p in pontos) / len(pontos)
    cy = sum(p[1] for p in pontos) / len(pontos)
    pygame.draw.polygon(arte, cor, [(cx + (x - cx) * encolher, cy + (y - cy) * encolher) for x, y in pontos])


class Altar(pygame.sprite.Sprite):
    def __init__(self, col, linha, assets):
        super().__init__()
        self.assets = assets
        largura, altura = LARGURA_ARTE * ESCALA_MUNDO, ALTURA_ARTE * ESCALA_MUNDO
        self.rect = pygame.Rect(col * TILE, (linha + 1) * TILE - altura, largura, altura)
        self.ativo = False
        self.coletados = 0
        self.meta = 1
        self.celebracao = None   # segundos desde o início da celebração (None = não começou)
        self.origem = (0, 0)     # de onde saem os diamantes (mundo)
        self.pedestal = self._montar_pedestal()
        self.brilho = pygame.transform.scale_by(assets.brilho_cristal, 3)
        self.mini = pygame.transform.scale_by(assets.cristal, 0.6)
        self.gradiente_feixe = self._montar_feixe()

    # -- recursos pré-renderizados ---------------------------------------------------
    @staticmethod
    def _montar_pedestal():
        arte = pygame.Surface((LARGURA_ARTE, ALTURA_ARTE), pygame.SRCALPHA)
        for (x, y, w, h) in ((3, 56, 42, 8), (8, 49, 32, 8), (13, 43, 22, 7)):  # três degraus
            pygame.draw.rect(arte, CONTORNO, (x, y, w, h), border_radius=2)
            pygame.draw.rect(arte, PEDRA, (x + 1, y + 1, w - 2, h - 2), border_radius=1)
            pygame.draw.line(arte, PEDRA_LUZ, (x + 2, y + 1), (x + w - 3, y + 1))
            pygame.draw.line(arte, PEDRA_SOMBRA, (x + 1, y + h - 2), (x + w - 2, y + h - 2))
        for x, y in ((6, 55), (9, 54), (40, 55), (37, 54)):  # florzinhas rosa
            arte.set_at((x, y), (255, 120, 180))
            arte.set_at((x, y - 1), (255, 190, 220))
        return arte

    @staticmethod
    def _montar_feixe():
        """Coluna de luz com bordas suaves (transparência cai nas laterais)."""
        largura, altura = 64, 8
        surf = pygame.Surface((largura, altura), pygame.SRCALPHA)
        for x in range(largura):
            distancia = abs(x - largura / 2) / (largura / 2)
            alfa = int(220 * (1 - distancia) ** 1.4)
            pygame.draw.line(surf, (255, 235, 248, alfa), (x, 0), (x, altura))
        return surf

    # -- celebração -------------------------------------------------------------------------------
    def iniciar(self, origem):
        self.celebracao = 0.0
        self.origem = origem

    def update(self, dt):
        if self.celebracao is not None:
            self.celebracao += dt

    @property
    def clarao(self):
        """Opacidade (0-255) do clarão branco na tela: sobe e desce em volta do momento do feixe."""
        if self.celebracao is None:
            return 0
        return int(255 * max(0.0, 1 - abs(self.celebracao - 1.25) / 0.55))

    def posicao_cristal(self, camera_x, offset_y):
        return (self.rect.x - camera_x + CENTRO_CRISTAL[0] * ESCALA_MUNDO,
                self.rect.y + offset_y + CENTRO_CRISTAL[1] * ESCALA_MUNDO)

    # -- desenho ---------------------------------------------------------------------------------------
    def desenhar(self, tela, camera_x, offset_y, tempo):
        centro = self.posicao_cristal(camera_x, offset_y)
        acesso = self.ativo or self.celebracao is not None
        if self.celebracao is not None and self.celebracao > TEMPO_FEIXE:
            self._desenhar_feixe(tela, centro)
        if acesso:
            pulso = 0.75 + 0.25 * math.sin(tempo * 4)
            brilho = self.brilho.copy()
            brilho.set_alpha(int(255 * pulso))
            tela.blit(brilho, brilho.get_rect(center=centro))

        arte = self.pedestal.copy()
        flutuar = math.sin(tempo * 2.2) * 2.5
        self._desenhar_marcadores(arte, tempo, flutuar, atras=True)
        self._desenhar_cristal(arte, flutuar, acesso)
        self._desenhar_marcadores(arte, tempo, flutuar, atras=False)
        tela.blit(pygame.transform.scale_by(arte, ESCALA_MUNDO), (self.rect.x - camera_x, self.rect.y + offset_y))

        if self.celebracao is not None:
            self._desenhar_diamantes_voando(tela, camera_x, offset_y, centro)
            self._desenhar_aneis(tela, centro)

    def _desenhar_cristal(self, arte, flutuar, acesso):
        cores = CRISTAL_ATIVO if acesso else CRISTAL_APAGADO
        cx, cy = CENTRO_CRISTAL[0], CENTRO_CRISTAL[1] + flutuar
        w, h = 9, 13   # meia-largura e meia-altura
        pontos = [(cx, cy - h), (cx + w, cy - h + 7), (cx + w, cy + h - 8), (cx, cy + h), (cx - w, cy + h - 8), (cx - w, cy - h + 7)]
        pygame.draw.polygon(arte, cores["contorno"], pontos)
        pygame.draw.polygon(arte, cores["claro"], [(cx, cy - h + 1), (cx - w + 1, cy - h + 7.5), (cx - w + 1, cy + h - 8.5), (cx, cy + h - 1)])
        pygame.draw.polygon(arte, cores["escuro"], [(cx, cy - h + 1), (cx + w - 1, cy - h + 7.5), (cx + w - 1, cy + h - 8.5), (cx, cy + h - 1)])
        pygame.draw.line(arte, cores["brilho"], (cx - 4, cy - 4), (cx - 4, cy + 3))
        arte.set_at((int(cx - 3), int(cy - 8)), cores["brilho"])
        arte.set_at((int(cx - 2), int(cy - 9)), cores["brilho"])

    def _desenhar_marcadores(self, arte, tempo, flutuar, atras):
        """Um marcador por diamante exigido: gemas acesas (coletados) e pontinhos apagados (faltam)."""
        total = max(1, self.meta)
        for k in range(total):
            angulo = math.tau * k / total + tempo * 0.8
            na_frente = math.sin(angulo) > 0
            if na_frente == atras:
                continue
            x = CENTRO_CRISTAL[0] + math.cos(angulo) * 21
            y = CENTRO_CRISTAL[1] + flutuar + math.sin(angulo) * 7 + 2
            if k < self.coletados:
                pontos = [(x, y - 3), (x + 2.5, y), (x, y + 3), (x - 2.5, y)]
                pygame.draw.polygon(arte, (140, 25, 95), [(px, py) for px, py in [(x, y - 4), (x + 3.5, y), (x, y + 4), (x - 3.5, y)]])
                pygame.draw.polygon(arte, (255, 130, 190), pontos)
                arte.set_at((int(x - 1), int(y - 1)), (255, 245, 250))
            else:
                arte.set_at((int(x), int(y)), (120, 105, 150))
                arte.set_at((int(x) + 1, int(y)), (150, 135, 180))

    def _desenhar_feixe(self, tela, centro):
        t = self.celebracao - TEMPO_FEIXE
        crescimento = min(1.0, t / 0.35)
        largura = int((46 + math.sin(t * 25) * 6) * crescimento)
        altura = max(1, int(centro[1]))
        feixe = pygame.transform.scale(self.gradiente_feixe, (max(2, largura), altura))
        tela.blit(feixe, feixe.get_rect(midbottom=(centro[0], centro[1])))

    def _desenhar_aneis(self, tela, centro):
        t = self.celebracao - TEMPO_FEIXE
        if t < 0:
            return
        for i in range(3):
            tt = t - i * 0.35
            if tt <= 0:
                continue
            raio = int(tt * 230)
            alfa = int(200 * max(0.0, 1 - tt / 1.6))
            if alfa <= 0 or raio > 520:
                continue
            anel = pygame.Surface((raio * 2 + 6, raio * 2 + 6), pygame.SRCALPHA)
            pygame.draw.circle(anel, (255, 215, 238, alfa), (raio + 3, raio + 3), raio, 3)
            tela.blit(anel, anel.get_rect(center=(centro[0], centro[1])))

    def _desenhar_diamantes_voando(self, tela, camera_x, offset_y, centro):
        """Os diamantes coletados saem do jogador e voam em arco até o cristal."""
        quantidade = max(1, self.meta)
        for i in range(quantidade):
            p = (self.celebracao - i * 0.06) / (TEMPO_VOO - 0.5)
            if p <= 0 or p >= 1:
                continue
            suave = p * p * (3 - 2 * p)
            x0, y0 = self.origem[0] - camera_x, self.origem[1] + offset_y
            x = x0 + (centro[0] - x0) * suave
            y = y0 + (centro[1] - y0) * suave - math.sin(math.pi * suave) * 70
            tela.blit(self.mini, self.mini.get_rect(center=(x, y)))
