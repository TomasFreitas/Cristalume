"""Tela de Game Over."""
import pygame

from ..fundo import Fundo
from ..settings import *
from ..ui import Botao, desenhar_texto, desenhar_titulo
from .base import Cena


class CenaFim(Cena):
    def __init__(self, jogo, indice, cristais):
        super().__init__(jogo)
        self.indice = indice
        self.cristais = cristais
        self.fundo = Fundo(self.assets)
        self.tempo = 0.0
        fonte = self.assets.fontes["botao"]
        self.botoes = [
            Botao((LARGURA // 2, 340), "Tentar novamente", fonte, self._reiniciar, (420, 62), assets=self.assets, variante="primario"),
            Botao((LARGURA // 2, 420), "Menu principal", fonte, self._menu, (420, 62), assets=self.assets, variante="secundario"),
        ]
        jogo.musica.parar()
        self.assets.tocar("derrota")

    def _reiniciar(self):
        self.assets.tocar("clique")
        self.jogo.mudar_cena("fase", indice=self.indice)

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

    def desenhar(self, tela):
        self.fundo.desenhar(tela, self.tempo * 30, self.tempo)
        fontes = self.assets.fontes
        desenhar_titulo(tela, fontes["titulo"], "GAME OVER", COR_TITULO, COR_TEXTO_SOMBRA, (LARGURA // 2, 125), espessura=5)
        desenhar_texto(tela, fontes["media"], f"Diamantes nesta fase: {self.cristais}", COR_TEXTO, (LARGURA // 2, 235))
        for botao in self.botoes:
            botao.desenhar(tela)
