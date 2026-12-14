"""Menu principal: título em destaque, personagens correndo no chão e botões Jogar / Sair."""
import math
import random
import sys

import pygame

from ..fundo import Fundo
from ..settings import *
from ..logo import Logo
from ..ui import Botao, desenhar_faixa, desenhar_texto
from .base import Cena

ALTURA_CHAO = 96
ESCALA_HEROIS = 2          # amplia de novo os sprites do mundo (2x) -> 4x no menu
VELOCIDADE_CORRIDA = 150   # px/s
DISTANCIA_PERSEGUIDOR = 240


class CenaMenu(Cena):
    def __init__(self, jogo):
        super().__init__(jogo)
        jogo.musica.tocar("menu")
        self.fundo = Fundo(self.assets)
        self.logo = Logo()
        self.tempo = 0.0
        self.indice = 0  # botão selecionado (teclado ou mouse)
        fonte = self.assets.fontes["botao"]
        self.botoes = [
            Botao((LARGURA // 2, 262), "Jogar", fonte, self._jogar, (320, 62), assets=self.assets, variante="primario"),
            Botao((LARGURA // 2, 336), "Sair", fonte, self._sair, (320, 62), assets=self.assets, variante="secundario"),
        ]
        if sys.platform == "emscripten":  # no navegador não há janela para fechar
            del self.botoes[1]
        self._preparar_cenario()

    # -- preparação (feita uma vez) -----------------------------------------------
    def _preparar_cenario(self):
        rng = random.Random(5)
        self.chao_y = ALTURA - ALTURA_CHAO
        self.chao = self.assets.criar_bloco_terreno(LARGURA, ALTURA_CHAO)
        self.decoracao = [(rng.randrange(20, LARGURA - 20), rng.choice(self.assets.decoracoes)) for _ in range(9)]
        self.arvores = [(60, False), (130, True), (835, False), (900, True)]
        ampliar = lambda f: pygame.transform.scale_by(f, ESCALA_HEROIS)
        self.twiggy = [ampliar(f) for f in self.assets.jogador["correndo"][0]]
        self.twiggy_fps = self.assets.jogador["correndo"][1]
        frames_bot, self.bot_fps = self.assets.inimigo["andando"]
        self.bot = [ampliar(f) for f in frames_bot]  # o sprite original já olha para a direita
        self.diamantes = [(rng.uniform(110, 250) if i % 2 else rng.uniform(710, 850), rng.uniform(235, 395), rng.uniform(0, 6.28))
                          for i in range(6)]
        self.brilhos = [(rng.randrange(60, LARGURA - 60), rng.randrange(40, 330), rng.uniform(0, 6.28)) for _ in range(18)]
        self.diamante_grande = pygame.transform.scale_by(self.assets.cristal, 3)

    # -- ações ----------------------------------------------------------------------
    def _jogar(self):
        self.assets.tocar("clique")
        self.jogo.mudar_cena("fase")

    def _sair(self):
        self.jogo.rodando = False

    def tratar_evento(self, evento):
        if evento.type == pygame.MOUSEMOTION:
            for i, botao in enumerate(self.botoes):
                if botao.rect.collidepoint(evento.pos):
                    self.indice = i
        elif evento.type == pygame.KEYDOWN:
            if evento.key in (pygame.K_DOWN, pygame.K_s):
                self.indice = (self.indice + 1) % len(self.botoes)
            elif evento.key in (pygame.K_UP, pygame.K_w):
                self.indice = (self.indice - 1) % len(self.botoes)
            elif evento.key in (pygame.K_RETURN, pygame.K_SPACE):
                self.botoes[self.indice].ao_clicar()
        for botao in self.botoes:
            botao.tratar_evento(evento)

    def atualizar(self, dt):
        self.tempo += dt
        for i, botao in enumerate(self.botoes):
            botao.em_cima = i == self.indice

    # -- desenho --------------------------------------------------------------------
    def desenhar(self, tela):
        self.fundo.desenhar(tela, self.tempo * 40, self.tempo)
        self._desenhar_brilhos(tela)
        self._desenhar_diamantes(tela)
        self._desenhar_chao(tela)
        self._desenhar_correria(tela)
        self._desenhar_textos(tela)
        for botao in self.botoes:
            botao.desenhar(tela)

    def _desenhar_brilhos(self, tela):
        for x, y, fase in self.brilhos:
            tamanho = 2 + int(2 * max(0, math.sin(self.tempo * 2.5 + fase)))
            if tamanho > 2:
                pygame.draw.line(tela, (255, 255, 255), (x - tamanho, y), (x + tamanho, y), 2)
                pygame.draw.line(tela, (255, 255, 255), (x, y - tamanho), (x, y + tamanho), 2)

    def _desenhar_diamantes(self, tela):
        brilho = self.assets.brilho_cristal
        for x, y, fase in self.diamantes:
            centro = (x, y + math.sin(self.tempo * 2 + fase) * 8)
            tela.blit(brilho, brilho.get_rect(center=centro))
            tela.blit(self.assets.cristal, self.assets.cristal.get_rect(center=centro))

    def _desenhar_chao(self, tela):
        for x, arvore in self.arvores:
            imagem = self.assets.arvore  # mesma escala do jogo: contorno fino
            if arvore:
                imagem = pygame.transform.flip(imagem, True, False)
            tela.blit(imagem, imagem.get_rect(midbottom=(x, self.chao_y + 6)))
        tela.blit(self.chao, (0, self.chao_y))
        for x, decoracao in self.decoracao:
            tela.blit(decoracao, decoracao.get_rect(midbottom=(x, self.chao_y + 3)))

    def _desenhar_correria(self, tela):
        """Twiggy corre pelo chão com o Gum Bot atrás dela, em loop."""
        periodo = LARGURA + 400
        x_twiggy = (self.tempo * VELOCIDADE_CORRIDA) % periodo - 200
        x_bot = (self.tempo * VELOCIDADE_CORRIDA - DISTANCIA_PERSEGUIDOR) % periodo - 200
        base = self.chao_y + 4
        imagem = self.twiggy[int(self.tempo * self.twiggy_fps) % len(self.twiggy)]
        tela.blit(imagem, imagem.get_rect(midbottom=(x_twiggy, base)))
        imagem = self.bot[int(self.tempo * self.bot_fps) % len(self.bot)]
        tela.blit(imagem, imagem.get_rect(midbottom=(x_bot, base)))

    def _desenhar_textos(self, tela):
        fontes = self.assets.fontes
        self.logo.desenhar(tela, (LARGURA // 2, 102), self.tempo)
        desenhar_faixa(tela, fontes["media"], "Colete os diamantes. Encontre o portal.", (LARGURA // 2, 192))
        # diamantes grandes ao lado do logo
        for lado in (-1, 1):
            centro = (LARGURA // 2 + lado * (self.logo.largura // 2 + 50), 100 + math.sin(self.tempo * 2 + lado) * 6)
            tela.blit(self.diamante_grande, self.diamante_grande.get_rect(center=centro))
        desenhar_texto(tela, fontes["media"], "A/D ou setas: mover    Espaço: pular    M: música", COR_TEXTO,
                       (LARGURA // 2, ALTURA - 38))
