"""Cena da fase: carrega o mapa, roda física, colisões, regras e HUD."""
import math
import random

import pygame

from ..entities.bloco import Bloco
from ..entities.altar import DURACAO as DURACAO_ALTAR, Altar
from ..entities.cristal import Cristal
from ..entities.espinho import Espinho
from ..entities.inimigo import Inimigo
from ..entities.mola import Mola
from ..entities.plataforma_movel import PlataformaMovel
from ..entities.jogador import Jogador, teclas_pulo
from ..entities.portal import Portal
from ..entities.vida_extra import VidaExtra
from ..fundo import Fundo
from ..level_data import FASES
from ..settings import *
from ..ui import Hud, desenhar_texto
from .base import Cena

TECLAS_PULO = (pygame.K_SPACE, pygame.K_UP, pygame.K_w)


class CenaFase(Cena):
    def __init__(self, jogo, indice=0, total_cristais=0, vidas=VIDAS_INICIAIS):
        super().__init__(jogo)
        self.indice = indice
        self.total_anterior = total_cristais  # cristais das fases já concluídas
        config = FASES[indice]
        self.nome_fase = config["nome"]
        self.meta = config["meta"]
        self.eh_ultima = indice == len(FASES) - 1
        self.fundo = None  # criado depois do mapa
        jogo.musica.tocar("fase")
        self.hud = Hud(self.assets)

        self.solidos = pygame.sprite.Group()
        self.cristais = pygame.sprite.Group()
        self.vidas_extras = pygame.sprite.Group()
        self.espinhos = pygame.sprite.Group()
        self.inimigos = pygame.sprite.Group()
        self.molas = pygame.sprite.Group()
        self.moveis = pygame.sprite.Group()  # plataformas móveis (também estão em self.solidos)
        self.saida = None  # Portal (fases normais) ou Altar do Cristal (última fase)
        self.colunas_chao = set()
        self._carregar_mapa(config["mapa"])

        self.jogador = Jogador(self.spawn, self.solidos, self.assets, self.largura_mundo)
        self.vidas = vidas  # vem da fase anterior (ou VIDAS_INICIAIS numa partida nova)
        self.cristais_coletados = 0
        self.camera_x = 0.0
        self.tempo = 0.0
        self.particulas = []
        self.aviso = ""
        self.tempo_aviso = 0.0
        self.tempo_comemoracao = 0.0  # > 0 enquanto dura a celebração do altar

    # -- carregamento do mapa -------------------------------------------------
    def _carregar_mapa(self, mapa):
        linhas, colunas = len(mapa), len(mapa[0])
        self.largura_mundo = colunas * TILE
        self.altura_mundo = linhas * TILE
        self.offset_y = ALTURA - self.altura_mundo
        # Camada estática: terreno, plataformas e espinhos são pré-renderizados uma só vez
        self.camada_estatica = pygame.Surface((self.largura_mundo, self.altura_mundo), pygame.SRCALPHA)
        self.linha_chao = min(i for i, linha in enumerate(mapa) if "#" in linha)

        self._plantar_arvores(mapa)  # primeiro: ficam atrás do terreno e das plataformas
        for x, y, largura, altura in self._agrupar_retangulos(mapa, "#"):
            self._criar_terreno(x, y, largura, altura)
        for x, y, largura, _ in self._agrupar_retangulos(mapa, "="):
            self._criar_plataforma(x, y, largura)
        for y, linha in enumerate(mapa):
            for x, simbolo in enumerate(linha):
                self._criar_objeto(simbolo, x, y)
        self._decorar_terreno(mapa)
        self.colunas_chao = {x for x, s in enumerate(mapa[self.linha_chao]) if s == "#"}
        self.fundo = Fundo(self.assets)

    @staticmethod
    def _agrupar_retangulos(mapa, simbolo):
        """Junta tiles iguais em retângulos (x, y, largura, altura) em tiles.

        Percorre linha a linha; cada trecho horizontal contínuo vira um
        retângulo que cresce para baixo enquanto o mesmo trecho se repete.
        """
        usados = set()
        retangulos = []
        for y, linha in enumerate(mapa):
            x = 0
            while x < len(linha):
                if linha[x] != simbolo or (x, y) in usados:
                    x += 1
                    continue
                fim = x
                while fim + 1 < len(linha) and linha[fim + 1] == simbolo and (fim + 1, y) not in usados:
                    fim += 1
                altura = 1
                while y + altura < len(mapa) and all(mapa[y + altura][c] == simbolo for c in range(x, fim + 1)):
                    altura += 1
                usados.update((c, y + dy) for c in range(x, fim + 1) for dy in range(altura))
                retangulos.append((x, y, fim - x + 1, altura))
                x = fim + 1
        return retangulos

    def _criar_terreno(self, x, y, largura, altura):
        for dx in range(largura):
            for dy in range(altura):
                self.solidos.add(Bloco(((x + dx) * TILE, (y + dy) * TILE, TILE, TILE)))
        bloco = self.assets.criar_bloco_terreno(largura * TILE, altura * TILE)
        self.camada_estatica.blit(bloco, (x * TILE, y * TILE))

    def _criar_plataforma(self, x, y, largura):
        self.solidos.add(Bloco((x * TILE, y * TILE, largura * TILE, ALTURA_PLATAFORMA), unilateral=True))
        self.camada_estatica.blit(self.assets.criar_plataforma(largura * TILE), (x * TILE, y * TILE))

    def _plantar_arvores(self, mapa):
        """Árvores nascem no chão, só onde há espaço livre acima e em volta:
        nunca sobre buracos, sob plataformas ou no caminho de plataformas móveis."""
        rng = random.Random(11)
        colunas = len(mapa[0])
        colunas_moveis = {x for linha in mapa for x, c in enumerate(linha) if c in "MV"}
        ultimo = -99
        for y, linha in enumerate(mapa):
            for x, simbolo in enumerate(linha):
                if simbolo != "#" or y < 3 or x - ultimo < 5 or x < 2 or x >= colunas - 2:
                    continue
                livre = all(mapa[y - dy][c] == "." for dy in (1, 2, 3) for c in range(x - 1, x + 2))
                sustentada = all(mapa[y][c] == "#" for c in range(x - 1, x + 2))
                longe_de_moveis = not any(abs(x - c) <= 4 for c in colunas_moveis)
                if livre and sustentada and longe_de_moveis and rng.random() < 0.8:
                    arvore = self.assets.arvore
                    if rng.random() < 0.5:
                        arvore = pygame.transform.flip(arvore, True, False)
                    centro = x * TILE + TILE // 2
                    self.camada_estatica.blit(arvore, arvore.get_rect(midbottom=(centro, y * TILE + 4)))
                    ultimo = x

    def _decorar_terreno(self, mapa):
        """Espalha matinhos e pedras sobre o chão (só onde o tile de cima está vazio)."""
        rng = random.Random(3)
        for y, linha in enumerate(mapa):
            for x, simbolo in enumerate(linha):
                if simbolo != "#" or y == 0 or mapa[y - 1][x] != "." or rng.random() > 0.4:
                    continue
                decoracao = rng.choice(self.assets.decoracoes)
                centro = x * TILE + rng.randint(14, TILE - 14)
                self.camada_estatica.blit(decoracao, decoracao.get_rect(midbottom=(centro, y * TILE + 3)))

    def _criar_objeto(self, simbolo, x, y):
        """Cria os objetos dinâmicos do mapa (terreno e plataformas já foram criados)."""
        if simbolo == "^":
            self.espinhos.add(Espinho(x, y))
            self.camada_estatica.blit(self.assets.tile_espinho, (x * TILE, y * TILE))
        elif simbolo == "C":
            self.cristais.add(Cristal(x, y, self.assets))
        elif simbolo == "H":
            self.vidas_extras.add(VidaExtra(x, y, self.assets))
        elif simbolo == "G":
            self.inimigos.add(Inimigo(x, y, self.solidos, self.espinhos, self.assets))
        elif simbolo == "S":
            self.molas.add(Mola(x, y, self.assets))
        elif simbolo in "MV":
            eixo, alcance = ("x", 2 * TILE) if simbolo == "M" else ("y", 2 * TILE)
            plataforma = PlataformaMovel(x, y, 2, eixo, alcance, self.assets)
            self.solidos.add(plataforma)
            self.moveis.add(plataforma)
        elif simbolo == "O":
            self.saida = Portal(x, y)
        elif simbolo == "F":
            self.saida = Altar(x, y, self.assets)
        elif simbolo == "P":
            self.spawn = (x * TILE + TILE // 2, (y + 1) * TILE)
            self.checkpoint = self.spawn

    # -- eventos --------------------------------------------------------------
    def tratar_evento(self, evento):
        if evento.type != pygame.KEYDOWN:
            return
        if evento.key in TECLAS_PULO:
            self.jogador.pedir_pulo()
        elif evento.key == pygame.K_ESCAPE:
            self.jogo.mudar_cena("menu")

    # -- atualização ----------------------------------------------------------
    def atualizar(self, dt):
        self.tempo += dt
        self._atualizar_camera(dt)
        self._atualizar_particulas(dt)
        self.tempo_aviso = max(0.0, self.tempo_aviso - dt)
        if self.tempo_comemoracao > 0:
            self._comemorar(dt)
            return
        self._atualizar_moveis(dt)
        self.jogador.update(dt)
        self.inimigos.update(dt)
        self.molas.update(dt)
        self._atualizar_checkpoint()
        self._coletar_cristais()
        self._coletar_vidas()
        self._checar_molas()
        self._checar_inimigos()
        self._checar_perigos()
        self._checar_saida()

    def _atualizar_moveis(self, dt):
        """Move as plataformas e carrega o jogador que está em cima delas."""
        jogador = self.jogador
        for plataforma in self.moveis:
            em_cima = (jogador.no_chao and jogador.rect.bottom == plataforma.rect.top
                       and jogador.rect.right > plataforma.rect.left and jogador.rect.left < plataforma.rect.right)
            plataforma.update(dt)
            if em_cima or plataforma.rect.colliderect(jogador.rect):
                jogador.mover_por(plataforma.dx, plataforma.dy)

    def _checar_molas(self):
        jogador = self.jogador
        for mola in self.molas:
            if jogador.vel.y > 0 and jogador.rect.colliderect(mola.rect) and jogador.rect.bottom <= mola.rect.top + 24:
                jogador.quicar(FORCA_MOLA)
                mola.acionar()
                self.assets.tocar("mola")
                self._emitir_particulas(mola.rect.midtop, [(255, 255, 255), (255, 175, 215), COR_CRISTAL_BRILHO])

    def _checar_inimigos(self):
        """Pisar por cima derrota o inimigo; encostar de lado tira uma vida."""
        jogador = self.jogador
        for inimigo in self.inimigos:
            if not inimigo.vivo or not jogador.rect.colliderect(inimigo.rect):
                continue
            if jogador.vel.y > 0 and jogador.rect.bottom - inimigo.rect.top <= 24:
                inimigo.esmagar()
                jogador.quicar(FORCA_PISAO)
                self.assets.tocar("esmagar")
                self._emitir_particulas(inimigo.rect.midtop, [(255, 255, 255), COR_CRISTAL_BRILHO, (120, 215, 255)])
            elif jogador.invencivel <= 0:
                self._perder_vida()
                return

    def _atualizar_checkpoint(self):
        """Ao pisar no chão firme, salva o início daquele trecho como respawn."""
        jogador = self.jogador
        coluna = jogador.rect.centerx // TILE
        if jogador.no_chao and coluna in self.colunas_chao and jogador.rect.bottom == self.linha_chao * TILE:
            inicio = coluna
            while inicio - 1 in self.colunas_chao:
                inicio -= 1
            self.checkpoint = ((inicio + 1) * TILE + TILE // 2, self.linha_chao * TILE)

    def _coletar_cristais(self):
        for cristal in pygame.sprite.spritecollide(self.jogador, self.cristais, True):
            self.cristais_coletados += 1
            self.assets.tocar("cristal")
            self._emitir_particulas(cristal.rect.center, [COR_CRISTAL_BRILHO, COR_CRISTAL])
        self.saida.ativo = self.cristais_coletados >= self.meta
        self.saida.coletados, self.saida.meta = self.cristais_coletados, self.meta  # o altar mostra o progresso

    def _coletar_vidas(self):
        """Coração de vida extra: só é pego se ainda há espaço (máximo VIDAS_MAXIMAS)."""
        if self.vidas >= VIDAS_MAXIMAS:
            return
        for coracao in pygame.sprite.spritecollide(self.jogador, self.vidas_extras, True):
            self.vidas = min(VIDAS_MAXIMAS, self.vidas + 1)
            self.assets.tocar("vida")
            self._emitir_particulas(coracao.rect.center, [(255, 120, 170), (255, 215, 235), (255, 255, 255)])
            self.aviso = "+1 vida!"
            self.tempo_aviso = 1.2
            if self.vidas >= VIDAS_MAXIMAS:
                break

    def _checar_perigos(self):
        caiu = self.jogador.rect.top > self.altura_mundo + 100
        tocou_espinho = (self.jogador.invencivel <= 0
                         and pygame.sprite.spritecollideany(self.jogador, self.espinhos))
        if caiu or tocou_espinho:
            self._perder_vida()

    def _perder_vida(self):
        self.vidas -= 1
        self.assets.tocar("dano")
        if self.vidas <= 0:
            self._terminar(venceu=False)
        else:
            self.jogador.renascer(self.checkpoint)

    def _checar_saida(self):
        if not self.jogador.rect.colliderect(self.saida.rect):
            return
        if not self.saida.ativo:
            faltam = self.meta - self.cristais_coletados
            self.aviso = f"Faltam {faltam} diamantes para abrir!"
            self.tempo_aviso = 0.1
        elif self.eh_ultima:
            self.tempo_comemoracao = DURACAO_ALTAR
            self.jogador.comemorando = True
            self.saida.iniciar(self.jogador.rect.center)
            self.assets.tocar("vitoria")
        else:
            self.assets.tocar("vitoria")
            self.jogo.mudar_cena("fase", indice=self.indice + 1, total_cristais=self.total_cristais, vidas=self.vidas)

    @property
    def total_cristais(self):
        return self.total_anterior + self.cristais_coletados

    def _comemorar(self, dt):
        """Altar: os diamantes voam, o cristal acende e sobe um feixe de luz; depois, tela final."""
        self.tempo_comemoracao -= dt
        self.saida.update(dt)
        if self.saida.celebracao > 1.2:   # confete depois do clarão
            centro = self.saida.rect.midtop
            for _ in range(3):
                self._emitir_confete((centro[0] + random.uniform(-110, 110), centro[1] + random.uniform(0, 60)))
        if self.tempo_comemoracao <= 0:
            self.jogo.mudar_cena("final", total_cristais=self.total_cristais)

    def _terminar(self, venceu):
        self.jogo.mudar_cena("fim", indice=self.indice, cristais=self.cristais_coletados)

    def _atualizar_camera(self, dt):
        alvo = self.jogador.rect.centerx - LARGURA / 2
        alvo = max(0, min(alvo, self.largura_mundo - LARGURA))
        self.camera_x += (alvo - self.camera_x) * min(1.0, 8 * dt)

    # -- partículas: [x, y, vx, vy, vida, cor, gravidade] ------------------------
    def _emitir_particulas(self, posicao, cores):
        for _ in range(12):
            angulo = random.uniform(0, math.tau)
            velocidade = random.uniform(80, 220)
            self.particulas.append([posicao[0], posicao[1], math.cos(angulo) * velocidade,
                                    math.sin(angulo) * velocidade, 0.5, random.choice(cores), 0])

    def _emitir_confete(self, posicao):
        cor = random.choice([(255, 90, 165), (255, 255, 255), (190, 100, 255), (255, 240, 120), (120, 220, 255)])
        self.particulas.append([posicao[0], posicao[1], random.uniform(-140, 140),
                                random.uniform(-380, -150), 1.6, cor, 500])

    def _atualizar_particulas(self, dt):
        for p in self.particulas:
            p[3] += p[6] * dt
            p[0] += p[2] * dt
            p[1] += p[3] * dt
            p[4] -= dt
        self.particulas = [p for p in self.particulas if p[4] > 0]

    def _clarao_cache(self, alfa):
        if not hasattr(self, "_clarao"):
            self._clarao = pygame.Surface((LARGURA, ALTURA))
            self._clarao.fill((255, 245, 252))
        self._clarao.set_alpha(alfa)
        return self._clarao

    # -- desenho ----------------------------------------------------------------
    def desenhar(self, tela):
        camera = int(self.camera_x)
        self.fundo.desenhar(tela, camera, self.tempo)
        tela.blit(self.camada_estatica, (-camera, self.offset_y))
        for plataforma in self.moveis:
            plataforma.desenhar(tela, camera, self.offset_y)
        for mola in self.molas:
            mola.desenhar(tela, camera, self.offset_y)
        for inimigo in self.inimigos:
            inimigo.desenhar(tela, camera, self.offset_y)
        self.saida.desenhar(tela, camera, self.offset_y, self.tempo)
        for cristal in self.cristais:
            cristal.desenhar(tela, camera, self.offset_y, self.tempo)
        for coracao in self.vidas_extras:
            coracao.desenhar(tela, camera, self.offset_y, self.tempo)
        self.jogador.desenhar(tela, camera, self.offset_y)
        for x, y, _, _, vida, cor, gravidade in self.particulas:
            posicao = (int(x - camera), int(y + self.offset_y))
            if gravidade:  # confete: retângulo pequeno
                pygame.draw.rect(tela, cor, (*posicao, 8, 5))
            else:
                pygame.draw.circle(tela, cor, posicao, max(1, int(vida * 6)))
        self.hud.desenhar(tela, self.vidas, self.cristais_coletados, self.meta)
        if self.tempo < 2.0:
            desenhar_texto(tela, self.assets.fontes["grande"], self.nome_fase, COR_TEXTO, (LARGURA // 2, 120))
        if self.tempo_aviso > 0:
            desenhar_texto(tela, self.assets.fontes["media"], self.aviso, COR_TEXTO, (LARGURA // 2, 90))
        clarao = getattr(self.saida, "clarao", 0)
        if clarao > 0:   # clarão branco no momento em que o cristal acende
            tela.blit(self._clarao_cache(clarao), (0, 0))
