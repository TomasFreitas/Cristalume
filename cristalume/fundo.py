"""Fundo em camadas para dar profundidade.

De trás para a frente:
  1. céu em camadas (pack Craftpix), deslizando devagar;
  2. três faixas de colinas contínuas (lilás -> rosa -> menta), cada uma com
     parallax diferente e árvores nascendo na crista;
  3. (a fase desenha o chão e os objetos por cima).

As colinas vão até a base da tela, então nos buracos do chão aparece colina
atrás (nada flutua) e as árvores nunca são "cortadas" pelo cenário.
Cada faixa é pré-renderizada uma vez numa Surface que repete sem emenda.
"""
import math
import random
import sys

import pygame

from .settings import *

PERIODO = LARGURA * 2  # largura da faixa pré-renderizada (repete sem emenda)

# No navegador, misturar várias camadas transparentes de tela cheia a cada quadro é caro demais:
# lá o céu é montado uma vez só (nuvens paradas) e as colinas continuam com parallax.
WEB = sys.platform == "emscripten"
CHAVE = (255, 0, 255)  # cor tratada como transparente nas faixas da versão web

# (parallax, y da crista, amplitude, cor, cor da borda, árvores, opacidade das árvores)
CAMADAS_COLINAS = [
    (0.12, 330, 55, (196, 180, 236), (178, 160, 226), 0, 0),
    (0.25, 372, 42, (224, 180, 218), (206, 158, 204), 9, 150),
    (0.42, 408, 28, (168, 216, 184), (140, 194, 160), 12, 215),
]


class Fundo:
    def __init__(self, assets):
        self.assets = assets
        rng = random.Random(21)
        self.colinas = [(fator, self._criar_faixa(rng, y, amp, cor, borda, arvores, opacidade))
                        for fator, y, amp, cor, borda, arvores, opacidade in CAMADAS_COLINAS]
        if WEB:
            self.ceu_parado = pygame.Surface((LARGURA, ALTURA)).convert()
            for imagem, _, _ in assets.ceu:
                self.ceu_parado.blit(imagem, (0, 0))
            self.colinas = [(fator, self._otimizar_faixa(faixa)) for fator, faixa in self.colinas]

    @staticmethod
    def _otimizar_faixa(faixa):
        """Corta o vazio acima das colinas e troca o alfa por cor-chave (blit muito mais barato).

        As árvores, que eram translúcidas, são misturadas antes com a cor média do céu.
        """
        topo = faixa.get_bounding_rect().top
        recorte = faixa.subsurface((0, topo, PERIODO, ALTURA - topo))
        base = pygame.Surface(recorte.get_size())
        base.fill((187, 180, 236))
        base.blit(recorte, (0, 0))
        vazio = pygame.mask.from_surface(recorte, 0)
        vazio.invert()
        vazio.to_surface(base, setcolor=CHAVE, unsetcolor=None)
        base = base.convert()
        base.set_colorkey(CHAVE, pygame.RLEACCEL)
        return base

    def _criar_faixa(self, rng, y_crista, amplitude, cor, cor_borda, quantidade_arvores, opacidade):
        faixa = pygame.Surface((PERIODO, ALTURA), pygame.SRCALPHA)
        fases = [rng.uniform(0, math.tau) for _ in range(3)]
        # soma de senos com período que divide PERIODO -> a faixa emenda nas pontas
        alturas = []
        for x in range(PERIODO):
            onda = (math.sin(math.tau * 2 * x / PERIODO + fases[0])
                    + 0.5 * math.sin(math.tau * 5 * x / PERIODO + fases[1])
                    + 0.25 * math.sin(math.tau * 11 * x / PERIODO + fases[2]))
            alturas.append(int(y_crista - amplitude * onda / 1.75))
        for x, topo in enumerate(alturas):
            pygame.draw.line(faixa, cor, (x, topo), (x, ALTURA))
            pygame.draw.line(faixa, cor_borda, (x, topo), (x, topo + 1))  # contorno fino na crista
        if quantidade_arvores:
            arvore = self.assets.arvore_pequena.copy()
            arvore.set_alpha(opacidade)  # um pouco "lavada" pela distância
            espaco = (PERIODO - 120) // quantidade_arvores
            for i in range(quantidade_arvores):
                x = 60 + i * espaco + rng.randint(-espaco // 4, espaco // 4)
                imagem = pygame.transform.flip(arvore, True, False) if rng.random() < 0.5 else arvore
                faixa.blit(imagem, imagem.get_rect(midbottom=(x, alturas[x] + 4)))
        return faixa

    def desenhar(self, tela, camera_x, tempo):
        if WEB:
            tela.blit(self.ceu_parado, (0, 0))
        else:
            self._desenhar_ceu(tela, camera_x, tempo)
        for fator, faixa in self.colinas:
            deslocamento = int(camera_x * fator + tempo * 3 * fator) % PERIODO
            y = ALTURA - faixa.get_height()  # na web a faixa vem cortada em cima
            tela.blit(faixa, (-deslocamento, y))
            tela.blit(faixa, (PERIODO - deslocamento, y))

    def _desenhar_ceu(self, tela, camera_x, tempo):
        """Cada camada de nuvem desliza devagar (câmera + deriva) e repete nas laterais."""
        for imagem, fator, deriva in self.assets.ceu:
            deslocamento = int(camera_x * fator + tempo * deriva) % LARGURA
            tela.blit(imagem, (-deslocamento, 0))
            if deslocamento:
                tela.blit(imagem, (LARGURA - deslocamento, 0))
