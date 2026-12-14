"""Geração de sprites (pixel art), sons e fontes.

Todos os assets são gerados por código, então o projeto não depende de
arquivos externos. Para trocar por arquivos reais, basta alterar este módulo.
"""
import array
import math
from pathlib import Path

import pygame

from .fonte import Fonte
from .settings import *

# --- Personagem: Twiggy (GrafxKid, licença CC0) -------------------------------
PASTA_PERSONAGEM = Path(__file__).resolve().parent.parent / "assets" / "twiggy"
TAMANHO_FRAME = 32          # cada frame da spritesheet tem 32x32 px
# nome da animação: (arquivo, frames por segundo, índices de frame a usar ou None = todos)
ANIMACOES_JOGADOR = {
    "parado": ("Idle.png", 6, None),
    "correndo": ("Running.png", 12, None),
    "pulo": ("Jumping.png", 1, None),
    "queda": ("Falling.png", 1, None),
    "dano": ("Hurt_e_Recovery.png", 1, [0]),
    "vitoria": ("Victory_Pose.png", 1, None),
}

# --- Cenário: Pastel 16x (Khang, CC0) --------------------------------------
ARQUIVO_CENARIO = Path(__file__).resolve().parent.parent / "assets" / "pastel" / "pastel.png"
# recortes (x, y, largura, altura) dentro da spritesheet; pixels do pack = 16 por tile
# o pack tem contorno de 2 px; recortamos 1 px de cada lado para ficar com 1 px, igual à Twiggy
RECORTE_BLOCO = (1, 1, 46, 46)
RECORTE_FAIXA = (1, 49, 46, 14)
RECORTE_ARVORE = (119, 3, 34, 61)
RECORTES_MATO = [(65, 35, 16, 13), (81, 39, 13, 9), (100, 40, 8, 8)]
RECORTES_PEDRA = [(65, 55, 15, 9), (81, 56, 14, 8), (98, 57, 12, 7)]
BORDA_BLOCO = 7   # largura (px do pack) dos cantos usados no "nine-slice"
# troca de cores: leva o pack para o tom rosa do jogo
TROCA_TERRENO = {
    (168, 200, 166): COR_GRAMA,
    (109, 141, 138): COR_GRAMA_ESCURA,
    (203, 129, 117): COR_TERRA,
    (226, 169, 126): (215, 140, 170),
    (101, 80, 87): (120, 60, 95),
}
# copa da árvore com o verde do cabelo da Twiggy (tons lidos do sprite dela)
COR_CABELO_CLARO = (205, 224, 66)
COR_CABELO_ESCURO = (104, 178, 41)
TROCA_ARVORE = {
    (168, 200, 166): COR_CABELO_CLARO,
    (109, 141, 138): COR_CABELO_ESCURO,
    (226, 169, 126): (232, 178, 140),
}
# contorno da árvore: bem suave (quase do tom do preenchimento) para o traço parecer fino
CONTORNO_ORIGINAL = (101, 80, 87)
CONTORNO_COPA = (140, 190, 50)       # verde só um pouco mais escuro que a copa
CONTORNO_TRONCO = (205, 148, 118)    # marrom suave
LINHA_COPA_TRONCO = 39               # linha (no recorte da árvore) onde a copa termina
# plataformas móveis: lilás, para o jogador distinguir das fixas
TROCA_MOVEL = {
    COR_GRAMA: (205, 175, 255),
    COR_GRAMA_ESCURA: (160, 120, 235),
    COR_TERRA: (150, 110, 205),
    (215, 140, 170): (175, 140, 225),
    (120, 60, 95): (85, 50, 130),
}
# decoração do chão: mesmo rosa do terreno, mas com contorno suave
TROCA_DECORACAO = {**TROCA_TERRENO, (101, 80, 87): (196, 96, 150)}

# --- Céu: Free Sky with Clouds (Craftpix, "Clouds 2") ------------------------
PASTA_CEU = Path(__file__).resolve().parent.parent / "assets" / "ceu"
# camada: (fator de parallax com a câmera, deriva em px/s). Camada 1 = mais distante.
CAMADAS_CEU = [(0.0, 0), (0.03, 5), (0.06, 9), (0.10, 14)]

# --- Arte do cristal (12x13 px, contorno de 1 px) ----------------------------
PALETA_CRISTAL = {"o": (150, 25, 95), "c": (225, 55, 145), "C": (255, 135, 195), "w": (255, 255, 255)}
ARTE_CRISTAL = [
    ".....oo.....",
    "....oCCo....",
    "...oCwCco...",
    "..oCwCCcco..",
    ".oCCCCCccco.",
    "oCCCCCCcccco",
    "oCCCCCCcccco",
    "oCCCCcccccco",
    ".oCCcccccco.",
    "..occcccco..",
    "...occcco...",
    "....occo....",
    ".....oo.....",
]

# --- Espinho: aglomerado de cristais escuros (desenhado em resolução de arte) -
COR_ESPINHO_CONTORNO = (62, 24, 100)
COR_ESPINHO_ESCURO = (112, 58, 170)
COR_ESPINHO_CLARO = (178, 128, 236)
COR_ESPINHO_PONTA = (255, 175, 220)
# (x esquerdo, largura, altura, inclinação da ponta) de cada cristal, em px de arte
CRISTAIS_ESPINHO = [(0, 9, 14, -1), (7, 10, 10, 1), (14, 10, 16, 0)]

# --- Coração de vida extra (11x10 px de arte) ---------------------------------
PALETA_VIDA = {"o": (150, 25, 95), "C": (255, 85, 140), "L": (255, 195, 220)}
ARTE_VIDA = [
    "..ooo.ooo..",
    ".oLCCoCCCo.",
    "oLCCCCCCCCo",
    "oLCCCCCCCCo",
    "oCCCCCCCCCo",
    ".oCCCCCCCo.",
    "..oCCCCCo..",
    "...oCCCo...",
    "....oCo....",
    ".....o.....",
]

# --- Mola: cogumelo pula-pula (22x14 px de arte) ------------------------------
COR_MOLA_CONTORNO = (120, 40, 95)
COR_MOLA_CHAPEU = (240, 95, 170)
COR_MOLA_CABO = (255, 238, 218)

def surface_de_arte(arte, paleta, escala=ESCALA_MUNDO):
    """Converte uma lista de strings em Surface com pixels ampliados."""
    altura, largura = len(arte), len(arte[0])
    pequena = pygame.Surface((largura, altura), pygame.SRCALPHA)
    for y, linha in enumerate(arte):
        for x, letra in enumerate(linha):
            if letra in paleta:
                pequena.set_at((x, y), paleta[letra])
    return pygame.transform.scale(pequena, (largura * escala, altura * escala))


def recolorir(surface, troca):
    """Devolve cópia da surface trocando cores conforme o dicionário {cor: nova_cor}."""
    copia = surface.copy()
    for x in range(copia.get_width()):
        for y in range(copia.get_height()):
            cor = copia.get_at((x, y))
            nova = troca.get((cor.r, cor.g, cor.b))
            if nova and cor.a:
                copia.set_at((x, y), (*nova, cor.a))
    return copia


def _ladrilhar(destino, origem, area, passo_x=0, passo_y=0):
    """Repete 'origem' (já recortada) dentro de 'area' do destino, para x e/ou y."""
    x0, y0, largura, altura = area
    destino.set_clip(area)
    for y in range(y0, y0 + altura, passo_y or altura):
        for x in range(x0, x0 + largura, passo_x or largura):
            destino.blit(origem, (x, y))
    destino.set_clip(None)


def _gerar_tom(frequencia, duracao, volume=0.3, slide=0.0, taxa=22050):
    """Gera um 'beep' retro como buffer de samples int16."""
    total = int(taxa * duracao)
    amostras = array.array("h")
    for i in range(total):
        t = i / taxa
        freq = frequencia + slide * t
        envelope = 1 - i / total
        onda = 1 if math.sin(2 * math.pi * freq * t) >= 0 else -1  # onda quadrada
        amostras.append(int(onda * envelope * volume * 32767))
    return amostras


def _sequencia(*notas):
    """Junta vários tons (frequencia, duracao, slide) em um só som."""
    buffer = array.array("h")
    for freq, dur, slide in notas:
        buffer.extend(_gerar_tom(freq, dur, slide=slide))
    return pygame.mixer.Sound(buffer=buffer.tobytes())


class Assets:
    """Carrega/gera tudo uma única vez. Criado depois do display."""

    def __init__(self):
        # fonte pixel art em escalas inteiras (ver fonte.py)
        self.fontes = {
            "titulo": Fonte(4),
            "grande": Fonte(3),
            "botao": Fonte(2),
            "media": Fonte(2),
            "pequena": Fonte(1),
        }
        self._criar_sprites_jogador()
        self.cristal = surface_de_arte(ARTE_CRISTAL, PALETA_CRISTAL)
        self.cristal_mini = surface_de_arte(ARTE_CRISTAL, PALETA_CRISTAL, 2)  # ícone do HUD
        self.vida_extra = surface_de_arte(ARTE_VIDA, PALETA_VIDA)
        self.brilho_cristal = self._criar_brilho((255, 255, 255), 24)
        self.coracao = self._criar_coracao(cheio=True)
        self.coracao_vazio = self._criar_coracao(cheio=False)
        self._carregar_cenario()
        self.mola = self._criar_mola()
        self._carregar_inimigo()
        self._carregar_ceu()
        self.tile_espinho = self._criar_tile_espinho()
        self.sons = self._criar_sons()

    # -- jogador ------------------------------------------------------------
    def _criar_sprites_jogador(self):
        """Carrega as spritesheets da Twiggy: self.jogador[nome] = (frames, fps)."""
        sheets = {}
        for nome, (arquivo, fps, indices) in ANIMACOES_JOGADOR.items():
            sheet = pygame.image.load(str(PASTA_PERSONAGEM / arquivo)).convert_alpha()
            total = sheet.get_width() // TAMANHO_FRAME
            frames = [sheet.subsurface((i * TAMANHO_FRAME, 0, TAMANHO_FRAME, TAMANHO_FRAME))
                      for i in range(total)]
            sheets[nome] = ([frames[i] for i in indices] if indices else frames, fps)
        # recorte comum: remove a margem transparente igual para todos os frames,
        # assim os pés ficam sempre alinhados com a base da hitbox
        todos = [f for frames, _ in sheets.values() for f in frames]
        area = todos[0].get_bounding_rect().unionall([f.get_bounding_rect() for f in todos])
        self.jogador = {
            nome: ([pygame.transform.scale_by(f.subsurface(area), ESCALA_MUNDO) for f in frames], fps)
            for nome, (frames, fps) in sheets.items()
        }

    # -- céu (camadas que emendam nas laterais) ------------------------------
    def _carregar_ceu(self):
        self.ceu = []
        for i, (fator, deriva) in enumerate(CAMADAS_CEU, start=1):
            imagem = pygame.image.load(str(PASTA_CEU / f"camada_{i}.png")).convert_alpha()
            imagem = pygame.transform.smoothscale(imagem, (LARGURA, ALTURA))
            self.ceu.append((imagem, fator, deriva))

    # -- cenário (pack Pastel) ----------------------------------------------
    def _carregar_cenario(self):
        folha = pygame.image.load(str(ARQUIVO_CENARIO)).convert_alpha()
        terreno = recolorir(folha, TROCA_TERRENO)
        self._bloco = terreno.subsurface(RECORTE_BLOCO)
        self._faixa = terreno.subsurface(RECORTE_FAIXA)
        self.arvore_pequena = self._criar_arvore(folha)   # na escala da arte (1x): usada nas colinas do fundo
        self.arvore = pygame.transform.scale_by(self.arvore_pequena, ESCALA_MUNDO)
        decoracao = recolorir(folha, TROCA_DECORACAO)
        self.decoracoes = [self._recortar_ampliar(decoracao, r) for r in RECORTES_MATO + RECORTES_PEDRA]

    @staticmethod
    def _criar_arvore(folha):
        """Recolore a árvore: contorno verde suave na copa e marrom suave no tronco."""
        arvore = recolorir(folha.subsurface(RECORTE_ARVORE), TROCA_ARVORE)
        for x in range(arvore.get_width()):
            for y in range(arvore.get_height()):
                cor = arvore.get_at((x, y))
                if cor.a and (cor.r, cor.g, cor.b) == CONTORNO_ORIGINAL:
                    novo = CONTORNO_COPA if y < LINHA_COPA_TRONCO else CONTORNO_TRONCO
                    arvore.set_at((x, y), (*novo, cor.a))
        return arvore.subsurface(arvore.get_bounding_rect()).copy()

    @staticmethod
    def _recortar_ampliar(folha, recorte):
        """Recorta rente ao desenho (sem margem transparente) e amplia na escala do mundo.
        Assim 'midbottom' = base real do objeto e ele assenta exatamente no chão."""
        parte = folha.subsurface(recorte)
        parte = parte.subsurface(parte.get_bounding_rect())
        return pygame.transform.scale_by(parte, ESCALA_MUNDO)

    def criar_bloco_terreno(self, largura, altura):
        """Bloco de terra com grama (largura/altura em px de tela), montado por nine-slice."""
        b = BORDA_BLOCO
        _, _, bw, bh = RECORTE_BLOCO
        lw, lh = largura // ESCALA_MUNDO, altura // ESCALA_MUNDO  # tamanho em px do pack
        surf = pygame.Surface((lw, lh), pygame.SRCALPHA)
        fonte = self._bloco
        miolo = fonte.subsurface((b, 16, 16, 16))  # trecho liso da terra, sem a grama
        _ladrilhar(surf, miolo, (b, b, lw - 2 * b, lh - 2 * b), 16, 16)
        _ladrilhar(surf, fonte.subsurface((b, 0, 16, b)), (b, 0, lw - 2 * b, b), 16)
        _ladrilhar(surf, fonte.subsurface((b, bh - b, 16, b)), (b, lh - b, lw - 2 * b, b), 16)
        _ladrilhar(surf, fonte.subsurface((0, b, b, 16)), (0, b, b, lh - 2 * b), 0, 16)
        _ladrilhar(surf, fonte.subsurface((bw - b, b, b, 16)), (lw - b, b, b, lh - 2 * b), 0, 16)
        for (cx, cy), (dx, dy) in {(0, 0): (0, 0), (bw - b, 0): (lw - b, 0),
                                   (0, bh - b): (0, lh - b), (bw - b, bh - b): (lw - b, lh - b)}.items():
            surf.blit(fonte, (dx, dy), (cx, cy, b, b))
        return pygame.transform.scale_by(surf, ESCALA_MUNDO)

    def criar_plataforma(self, largura, movel=False):
        """Faixa fina para plataformas flutuantes (3-slice horizontal).
        movel=True usa tons lilás para diferenciar das plataformas fixas."""
        b = BORDA_BLOCO
        _, _, fw, fh = RECORTE_FAIXA
        faixa = recolorir(self._faixa, TROCA_MOVEL) if movel else self._faixa
        lw = largura // ESCALA_MUNDO
        surf = pygame.Surface((lw, fh), pygame.SRCALPHA)
        _ladrilhar(surf, faixa.subsurface((b, 0, 16, fh)), (b, 0, lw - 2 * b, fh), 16)
        surf.blit(faixa, (0, 0), (0, 0, b, fh))
        surf.blit(faixa, (lw - b, 0), (fw - b, 0, b, fh))
        return pygame.transform.scale_by(surf, ESCALA_MUNDO)

    # -- efeitos ------------------------------------------------------------
    @staticmethod
    def _criar_brilho(cor, raio):
        surf = pygame.Surface((raio * 2, raio * 2), pygame.SRCALPHA)
        for r in range(raio, 0, -2):
            alfa = int(110 * (1 - r / raio) ** 2)
            pygame.draw.circle(surf, (*cor, alfa), (raio, raio), r)
        return surf

    @staticmethod
    def _criar_coracao(cheio):
        cor = (255, 70, 120) if cheio else (225, 175, 200)
        pequeno = pygame.Surface((9, 8), pygame.SRCALPHA)
        for x, y in [(1, 0), (2, 0), (6, 0), (7, 0)]:
            pequeno.set_at((x, y), cor)
        for x in range(0, 9):
            for y in (1, 2, 3):
                pequeno.set_at((x, y), cor)
        for y, (x0, x1) in zip((4, 5, 6, 7), ((1, 7), (2, 6), (3, 5), (4, 4))):
            for x in range(x0, x1 + 1):
                pequeno.set_at((x, y), cor)
        return pygame.transform.scale(pequeno, (36, 32))

    # -- tiles ----------------------------------------------------------------
    @staticmethod
    def _criar_tile_espinho():
        """Três cristais escuros de alturas diferentes, encostados na base do tile."""
        largura, altura = TILE // ESCALA_MUNDO, 16
        arte = pygame.Surface((largura, altura), pygame.SRCALPHA)
        for x0, w, h, inclina in CRISTAIS_ESPINHO:
            base = altura
            ponta = (x0 + w / 2 + inclina, base - h)
            pontos = [(x0, base), (x0 + w, base), ponta]
            pygame.draw.polygon(arte, COR_ESPINHO_CONTORNO, pontos)
            cx, cy = x0 + w / 2, base - h / 3
            miolo = [(cx + (px - cx) * 0.72, cy + (py - cy) * 0.72) for px, py in pontos]
            pygame.draw.polygon(arte, COR_ESPINHO_ESCURO, miolo)
            claro = [miolo[0], miolo[2], (ponta[0], base - 1)]
            pygame.draw.polygon(arte, COR_ESPINHO_CLARO, claro)
            arte.set_at((int(ponta[0]), int(ponta[1]) + 1), COR_ESPINHO_PONTA)
        surf = pygame.Surface((TILE, TILE), pygame.SRCALPHA)
        ampliada = pygame.transform.scale_by(arte, ESCALA_MUNDO)
        surf.blit(ampliada, (0, TILE - ampliada.get_height()))
        return surf

    # -- mola, inimigo, plataforma móvel -------------------------------------
    @staticmethod
    def _criar_mola():
        """Cogumelo fofo (26x20 px de arte): chapéu rosa com manchas, carinha e bochechas."""
        arte = pygame.Surface((26, 20), pygame.SRCALPHA)
        contorno, cabo, cabo_sombra = COR_MOLA_CONTORNO, COR_MOLA_CABO, (240, 208, 190)
        # cabo
        pygame.draw.rect(arte, contorno, (7, 9, 12, 11), border_radius=3)
        pygame.draw.rect(arte, cabo, (8, 9, 10, 10), border_radius=2)
        pygame.draw.rect(arte, cabo_sombra, (15, 11, 3, 8))
        # chapéu: contorno, crescente escura embaixo, cor principal e brilho
        pygame.draw.ellipse(arte, contorno, (0, 0, 26, 14))
        pygame.draw.ellipse(arte, (205, 70, 140), (1, 2, 24, 11))
        pygame.draw.ellipse(arte, COR_MOLA_CHAPEU, (1, 1, 24, 10))
        for x, y in ((4, 3), (5, 2), (6, 2), (7, 2), (3, 4)):
            arte.set_at((x, y), (255, 175, 215))
        # manchas brancas
        for centro in ((7, 5), (14, 3), (20, 6)):
            pygame.draw.circle(arte, (255, 255, 255), centro, 2)
        # carinha: olhos com brilho, bochechas e sorriso
        for x in (10, 15):
            pygame.draw.rect(arte, (70, 30, 70), (x, 12, 2, 3))
            arte.set_at((x, 12), (255, 255, 255))
        for x in (8, 17):
            pygame.draw.rect(arte, (255, 150, 175), (x, 15, 2, 1))
        arte.set_at((12, 16), (70, 30, 70))
        arte.set_at((13, 16), (70, 30, 70))
        return pygame.transform.scale_by(arte, ESCALA_MUNDO)

    def _carregar_inimigo(self):
        pasta = Path(__file__).resolve().parent.parent / "assets" / "gumbot"
        def frames_de(nome):
            sheet = pygame.image.load(str(pasta / nome)).convert_alpha()
            return [sheet.subsurface((i * 32, 0, 32, 32)) for i in range(sheet.get_width() // 32)]
        andando, ferido = frames_de("Walking.png"), frames_de("Hurt.png")
        todos = andando + ferido
        area = todos[0].get_bounding_rect().unionall([f.get_bounding_rect() for f in todos])
        ampliar = lambda f: pygame.transform.scale_by(f.subsurface(area), ESCALA_MUNDO)
        self.inimigo = {"andando": ([ampliar(f) for f in andando], 8), "ferido": ([ampliar(f) for f in ferido], 1)}

    # -- som --------------------------------------------------------------------
    @staticmethod
    def _criar_sons():
        if not pygame.mixer.get_init():
            return {}
        return {
            "pulo": _sequencia((300, 0.12, 900)),
            "cristal": _sequencia((880, 0.07, 0), (1320, 0.14, 0)),
            "dano": _sequencia((220, 0.18, -600)),
            "vitoria": _sequencia((523, 0.12, 0), (659, 0.12, 0), (784, 0.12, 0), (1047, 0.3, 0)),
            "derrota": _sequencia((392, 0.2, 0), (330, 0.2, 0), (262, 0.4, -80)),
            "clique": _sequencia((600, 0.05, 0)),
            "mola": _sequencia((250, 0.16, 1500)),
            "vida": _sequencia((660, 0.08, 0), (880, 0.08, 0), (1320, 0.2, 0)),
            "esmagar": _sequencia((520, 0.05, -2500), (200, 0.07, 0)),
        }

    def tocar(self, nome):
        som = self.sons.get(nome)
        if som:
            som.play()
