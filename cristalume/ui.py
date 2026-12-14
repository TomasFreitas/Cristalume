"""Componentes de interface: texto, botão e HUD."""
import math

import pygame

from .assets import ARTE_CRISTAL, PALETA_CRISTAL, surface_de_arte
from .settings import *


def desenhar_texto(tela, fonte, texto, cor, centro, sombra=True):
    """Desenha texto centralizado com sombra opcional. Retorna o rect usado."""
    imagem = fonte.render(texto, True, cor)
    rect = imagem.get_rect(center=centro)
    if sombra:
        sombra_img = fonte.render(texto, True, COR_TEXTO_SOMBRA)
        tela.blit(sombra_img, rect.move(3, 3))
    tela.blit(imagem, rect)
    return rect


def desenhar_titulo(tela, fonte, texto, cor, cor_contorno, centro, espessura=5):
    """Texto estilo 'adesivo': contorno grosso ao redor + preenchimento + sombra embaixo."""
    contorno = fonte.render(texto, True, cor_contorno)
    rect = contorno.get_rect(center=centro)
    for dx in range(-espessura, espessura + 1):
        for dy in range(-espessura, espessura + 1):
            if dx * dx + dy * dy <= espessura * espessura:
                tela.blit(contorno, rect.move(dx, dy + espessura))
    tela.blit(fonte.render(texto, True, cor), rect)


PROFUNDIDADE_ARTE = 3   # espessura do botão em px de arte (6 px de tela)
CHANFRO = 4             # corte nos cantos: dá o formato de gema lapidada
CORES_BOTAO = {
    # variante: (contorno, profundidade, (topo, base) normal, (topo, base) selecionado)
    "primario": ((120, 40, 95), (172, 52, 122), ((255, 140, 196), (236, 84, 156)), ((255, 182, 222), (255, 120, 186))),
    "secundario": ((70, 35, 120), (104, 62, 176), ((204, 166, 255), (150, 100, 226)), ((228, 200, 255), (182, 132, 248))),
}


def _pontos_gema(w, h, inset=0, c=CHANFRO):
    """Octógono com cantos cortados (retângulo 'lapidado'), recuado em 'inset' px."""
    i = inset
    w, h = w - 1, h - 1  # último pixel válido (desenhar em x=w ou y=h cortaria a borda direita/inferior)
    return [(c, i), (w - c, i), (w - i, c), (w - i, h - c), (w - c, h - i), (c, h - i), (i, h - c), (i, c)]


def _montar_botao(w, h, variante, selecionado):
    """Devolve (arte, máscara da face) em resolução de arte. Ampliado só na hora de desenhar."""
    contorno, profundidade, normal, destacado = CORES_BOTAO[variante]
    topo, base = destacado if selecionado else normal
    face_h = h - PROFUNDIDADE_ARTE
    arte = pygame.Surface((w, h), pygame.SRCALPHA)
    # espessura: mesma forma deslocada para baixo
    deslocar = lambda pts: [(x, y + PROFUNDIDADE_ARTE) for x, y in pts]
    pygame.draw.polygon(arte, contorno, deslocar(_pontos_gema(w, face_h)))
    pygame.draw.polygon(arte, profundidade, deslocar(_pontos_gema(w, face_h, 1)))
    # face: contorno + degradê vertical recortado no formato
    pygame.draw.polygon(arte, contorno, _pontos_gema(w, face_h))
    mascara = pygame.Surface((w, h), pygame.SRCALPHA)
    pygame.draw.polygon(mascara, (255, 255, 255, 255), _pontos_gema(w, face_h, 1))
    degrade = pygame.Surface((w, h), pygame.SRCALPHA)
    for y in range(face_h):
        t = y / max(1, face_h - 1)
        pygame.draw.line(degrade, tuple(int(topo[i] + (base[i] - topo[i]) * t) for i in range(3)), (0, y), (w, y))
    degrade.blit(mascara, (0, 0), special_flags=pygame.BLEND_RGBA_MIN)
    arte.blit(degrade, (0, 0))
    # brilho no topo e listras diagonais de vidro, à esquerda
    pygame.draw.line(arte, (255, 232, 245), (CHANFRO + 1, 2), (w - CHANFRO - 2, 2))
    listras = pygame.Surface((w, h), pygame.SRCALPHA)
    for x0, largura in ((w // 4, 5), (w // 4 + 9, 2)):
        pygame.draw.polygon(listras, (255, 255, 255, 70), [(x0 + 6, 1), (x0 + 6 + largura, 1), (x0 + largura, face_h), (x0, face_h)])
    listras.blit(mascara, (0, 0), special_flags=pygame.BLEND_RGBA_MIN)
    arte.blit(listras, (0, 0))
    return arte, mascara


def _icone_botao(variante):
    """Ícone na esquerda do botão: gema (principal) ou estrelinha (secundário)."""
    if variante == "primario":
        return surface_de_arte(ARTE_CRISTAL, PALETA_CRISTAL, 1)
    estrela = pygame.Surface((9, 9), pygame.SRCALPHA)
    cor = (255, 255, 255)
    pygame.draw.line(estrela, cor, (4, 0), (4, 8))
    pygame.draw.line(estrela, cor, (0, 4), (8, 4))
    for x, y in ((3, 3), (5, 3), (3, 5), (5, 5)):
        estrela.set_at((x, y), (255, 235, 255))
    return estrela


class Botao:
    """Botão em pixel art, formato de gema. 'em_cima' = selecionado (mouse ou teclado):
    sobe e balança, fica mais claro, um brilho passa por ele e diamantes aparecem ao lado."""

    _cache = {}
    _icones = {}

    def __init__(self, centro, texto, fonte, ao_clicar, tamanho=(320, 62), assets=None, variante="primario"):
        self.rect = pygame.Rect((0, 0), tamanho)
        self.rect.center = centro
        self.texto = texto
        self.fonte = fonte
        self.ao_clicar = ao_clicar
        self.assets = assets
        self.variante = variante
        self.em_cima = False

    def tratar_evento(self, evento):
        if evento.type == pygame.MOUSEMOTION:
            self.em_cima = self.rect.collidepoint(evento.pos)
        elif evento.type == pygame.MOUSEBUTTONDOWN and evento.button == 1:
            if self.rect.collidepoint(evento.pos):
                self.ao_clicar()

    def _base(self):
        chave = (self.rect.size, self.variante, self.em_cima)
        if chave not in Botao._cache:
            w, h = self.rect.width // ESCALA_MUNDO, self.rect.height // ESCALA_MUNDO
            Botao._cache[chave] = _montar_botao(w, h, self.variante, self.em_cima)
        return Botao._cache[chave]

    def desenhar(self, tela):
        tempo = pygame.time.get_ticks() / 1000
        arte, mascara = self._base()
        arte = arte.copy()
        w, h = arte.get_size()
        face_h = h - PROFUNDIDADE_ARTE
        if self.variante not in Botao._icones:
            Botao._icones[self.variante] = _icone_botao(self.variante)
        icone = Botao._icones[self.variante]
        arte.blit(icone, (CHANFRO + 5, (face_h - icone.get_height()) // 2 + 1))
        if self.em_cima:  # faixa de luz atravessando o botão
            x = (tempo * 70) % (w + 40) - 20
            luz = pygame.Surface((w, h), pygame.SRCALPHA)
            pygame.draw.polygon(luz, (255, 255, 255, 110), [(x + 8, 0), (x + 16, 0), (x + 8, face_h), (x, face_h)])
            luz.blit(mascara, (0, 0), special_flags=pygame.BLEND_RGBA_MIN)
            arte.blit(luz, (0, 0))
        elevacao = -4 + math.sin(tempo * 6) * 2 if self.em_cima else 0
        destino = self.rect.move(0, elevacao)
        tela.blit(pygame.transform.scale_by(arte, ESCALA_MUNDO), destino)
        contorno = CORES_BOTAO[self.variante][0]
        centro_texto = (destino.centerx + 12, destino.top + face_h * ESCALA_MUNDO // 2)
        desenhar_titulo(tela, self.fonte, self.texto, COR_TEXTO, contorno, centro_texto, espessura=2)
        if self.em_cima and self.assets:
            self._desenhar_diamantes(tela, destino, tempo)

    def _desenhar_diamantes(self, tela, destino, tempo):
        brilho, diamante = self.assets.brilho_cristal, self.assets.cristal
        for lado in (-1, 1):
            x = destino.centerx + lado * (destino.width // 2 + 30)
            y = destino.centery - 3 + math.sin(tempo * 5 + lado) * 4
            tela.blit(brilho, brilho.get_rect(center=(x, y)))
            tela.blit(diamante, diamante.get_rect(center=(x, y)))


def desenhar_faixa(tela, fonte, texto, centro):
    """Faixa (ribbon) em pixel art com texto, para subtítulos."""
    imagem = fonte.render(texto, True, COR_TEXTO)
    w = (imagem.get_width() + 56) // ESCALA_MUNDO
    h = (imagem.get_height() + 10) // ESCALA_MUNDO
    cauda = 12
    total_w, total_h = w + 2 * cauda, h + 5
    arte = pygame.Surface((total_w, total_h), pygame.SRCALPHA)
    contorno, profundidade, (topo, base), _ = CORES_BOTAO["secundario"]
    for lado in (0, 1):  # caudas com corte em V
        x0 = 0 if lado == 0 else total_w - cauda - 4
        xd = x0 + cauda + 4 - (1 if lado == 1 else 0)  # última coluna válida na cauda direita
        pts = [(x0, 4), (xd, 4), (xd, h + 4), (x0, h + 4),
               (x0 + (5 if lado == 0 else cauda - 1), 4 + h // 2)]
        pygame.draw.polygon(arte, contorno, pts)
        interno = [(x0 + 1, 5), (xd - 1, 5), (xd - 1, h + 3), (x0 + 1, h + 3),
                   (x0 + (6 if lado == 0 else cauda - 2), 4 + h // 2)]
        pygame.draw.polygon(arte, profundidade, interno)
    pygame.draw.rect(arte, contorno, (cauda, 0, w, h))
    for y in range(h - 2):
        t = y / max(1, h - 3)
        pygame.draw.line(arte, tuple(int(topo[i] + (base[i] - topo[i]) * t) for i in range(3)),
                         (cauda + 1, 1 + y), (cauda + w - 2, 1 + y))
    pygame.draw.line(arte, (255, 240, 255), (cauda + 2, 2), (cauda + w - 3, 2))
    grande = pygame.transform.scale_by(arte, ESCALA_MUNDO)
    destino = grande.get_rect(center=centro)
    tela.blit(grande, destino)
    desenhar_titulo(tela, fonte, texto, COR_TEXTO, contorno, (destino.centerx, destino.top + h * ESCALA_MUNDO // 2), espessura=2)


class Hud:
    """Mostra vidas (corações) e cristais coletados."""

    def __init__(self, assets):
        self.assets = assets

    def desenhar(self, tela, vidas, cristais, meta):
        for i in range(max(VIDAS_INICIAIS, vidas)):  # mostra mais corações se achou vidas extras
            imagem = self.assets.coracao if i < vidas else self.assets.coracao_vazio
            tela.blit(imagem, (16 + i * 42, 14))
        tela.blit(self.assets.cristal_mini, (LARGURA - 170, 12))
        cor = COR_VITORIA if cristais >= meta else COR_TEXTO
        desenhar_texto(tela, self.assets.fontes["media"], f"{cristais}/{meta}", cor, (LARGURA - 90, 30))
