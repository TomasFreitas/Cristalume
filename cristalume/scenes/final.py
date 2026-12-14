"""Tela de parabéns depois do Altar do Cristal."""
import math
import random

import pygame

from ..fundo import Fundo
from ..settings import *
from ..ui import Botao, desenhar_texto, desenhar_titulo
from .base import Cena

CORES_CONFETE = [(255, 90, 165), (255, 255, 255), (190, 100, 255), (255, 240, 120), (120, 220, 255)]


class CenaFinal(Cena):
    def __init__(self, jogo, total_cristais):
        super().__init__(jogo)
        self.total_cristais = total_cristais
        jogo.musica.tocar("menu")
        self.fundo = Fundo(self.assets)
        self.tempo = 0.0
        self.confete = [self._novo_confete(aleatorio_y=True) for _ in range(90)]
        fonte = self.assets.fontes["botao"]
        self.botoes = [
            Botao((LARGURA // 2, 380), "Jogar de novo", fonte, self._reiniciar, (420, 62), assets=self.assets, variante="primario"),
            Botao((LARGURA // 2, 455), "Menu principal", fonte, self._menu, (420, 62), assets=self.assets, variante="secundario"),
        ]

    @staticmethod
    def _novo_confete(aleatorio_y=False):
        y = random.uniform(-ALTURA, ALTURA) if aleatorio_y else random.uniform(-40, 0)
        return [random.uniform(0, LARGURA), y, random.uniform(60, 160), random.choice(CORES_CONFETE), random.uniform(0, 6.28)]

    def _reiniciar(self):
        self.assets.tocar("clique")
        self.jogo.mudar_cena("fase")

    def _menu(self):
        self.assets.tocar("clique")
        self.jogo.mudar_cena("menu")

    def tratar_evento(self, evento):
        for botao in self.botoes:
            botao.tratar_evento(evento)
        if evento.type == pygame.KEYDOWN and evento.key == pygame.K_RETURN:
            self._reiniciar()
        elif evento.type == pygame.KEYDOWN and evento.key == pygame.K_ESCAPE:
            self._menu()

    def atualizar(self, dt):
        self.tempo += dt
        for c in self.confete:
            c[1] += c[2] * dt
            if c[1] > ALTURA:
                c[:] = self._novo_confete()

    def desenhar(self, tela):
        self.fundo.desenhar(tela, self.tempo * 30, self.tempo)
        for x, y, _, cor, fase in self.confete:
            largura = 4 + abs(math.sin(self.tempo * 4 + fase)) * 6
            pygame.draw.rect(tela, cor, (x + math.sin(self.tempo + fase) * 12, y, largura, 6))
        fontes = self.assets.fontes
        pulso = math.sin(self.tempo * 3) * 5
        desenhar_titulo(tela, fontes["titulo"], "Parabéns!", COR_TITULO, COR_TEXTO_SOMBRA, (LARGURA // 2, 120 + pulso), espessura=5)
        desenhar_texto(tela, fontes["media"], "Você completou Cristalume", COR_TEXTO, (LARGURA // 2, 215))
        tela.blit(self.assets.cristal_mini, (LARGURA // 2 - 230, 262))
        desenhar_texto(tela, fontes["media"], f"{self.total_cristais} diamantes coletados", COR_VITORIA, (LARGURA // 2 + 20, 275))
        for botao in self.botoes:
            botao.desenhar(tela)
