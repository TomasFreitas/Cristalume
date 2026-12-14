"""Classe principal: janela, loop de jogo e troca de cenas."""
import asyncio

import pygame

from .assets import Assets
from .musica import Musica
from .scenes.fase import CenaFase
from .scenes.fim import CenaFim
from .scenes.final import CenaFinal
from .scenes.menu import CenaMenu
from .settings import *

DT_MAXIMO = 0.05  # evita "teletransporte" se o jogo travar por um instante


class Jogo:
    def __init__(self):
        pygame.mixer.pre_init(22050, -16, 1, 512)
        pygame.init()
        try:
            pygame.mixer.init()
        except pygame.error:
            print("Aviso: sem áudio disponível, rodando mudo.")
        self.tela = pygame.display.set_mode((LARGURA, ALTURA))
        pygame.display.set_caption(TITULO)
        self.relogio = pygame.time.Clock()
        self.assets = Assets()
        self.musica = Musica()

        self.cenas = {"menu": CenaMenu, "fase": CenaFase, "fim": CenaFim, "final": CenaFinal}
        self.cena = None
        self.mudar_cena("menu")
        self.rodando = True

    def mudar_cena(self, nome, **parametros):
        self.cena = self.cenas[nome](self, **parametros)

    async def executar(self):
        while self.rodando:
            dt = min(self.relogio.tick(FPS) / 1000, DT_MAXIMO)
            for evento in pygame.event.get():
                if evento.type == pygame.QUIT:
                    self.rodando = False
                elif evento.type == pygame.KEYDOWN and evento.key == pygame.K_m:
                    self.musica.alternar()  # M liga/desliga a música em qualquer tela
                else:
                    self.cena.tratar_evento(evento)
            self.cena.atualizar(dt)
            self.cena.desenhar(self.tela)
            pygame.display.flip()
            await asyncio.sleep(0)  # devolve o controle ao navegador na versão web
        pygame.quit()
