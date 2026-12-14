"""Inimigo Gum Bot: patrulha o chão e vira ao encontrar parede, buraco ou espinho.
Dá para derrotá-lo pulando em cima; encostar de lado tira uma vida."""
import pygame

from ..settings import *


class Inimigo(pygame.sprite.Sprite):
    TEMPO_ACHATADO = 0.4

    def __init__(self, col, linha, solidos, espinhos, assets):
        super().__init__()
        self.solidos, self.espinhos, self.assets = solidos, espinhos, assets
        frames, _ = assets.inimigo["andando"]
        largura, altura = frames[0].get_size()
        self.rect = pygame.Rect(0, 0, largura - 6, altura - 2)
        self.rect.midbottom = (col * TILE + TILE // 2, (linha + 1) * TILE)
        self.pos_x = float(self.rect.x)
        self.direcao = -1
        self.relogio = 0.0
        self.vivo = True
        self.tempo_morte = 0.0

    def esmagar(self):
        self.vivo = False
        self.tempo_morte = self.TEMPO_ACHATADO

    def update(self, dt):
        self.relogio += dt
        if not self.vivo:
            self.tempo_morte -= dt
            if self.tempo_morte <= 0:
                self.kill()
            return
        self.pos_x += self.direcao * VELOCIDADE_INIMIGO * dt
        self.rect.x = round(self.pos_x)
        if self._deve_virar():
            self.direcao *= -1
            self.pos_x += self.direcao * 2  # sai da parede/borda para não travar
            self.rect.x = round(self.pos_x)

    def _deve_virar(self):
        """Olha um pouco à frente: parede, espinho ou falta de chão."""
        frente = self.rect.right + 2 if self.direcao > 0 else self.rect.left - 3
        parede = pygame.Rect(frente, self.rect.top + 4, 1, self.rect.height - 8)
        chao = pygame.Rect(frente, self.rect.bottom + 2, 1, 2)
        batida = parede.collidelist([b.rect for b in self.solidos if not b.unilateral]) != -1
        espinho = parede.collidelist([e.rect for e in self.espinhos]) != -1
        sem_chao = chao.collidelist([b.rect for b in self.solidos]) == -1
        return batida or espinho or sem_chao

    def desenhar(self, tela, camera_x, offset_y):
        nome = "andando" if self.vivo else "ferido"
        frames, fps = self.assets.inimigo[nome]
        imagem = frames[int(self.relogio * fps) % len(frames)]
        if self.direcao < 0:  # o sprite original olha para a direita
            imagem = pygame.transform.flip(imagem, True, False)
        if not self.vivo:  # achatado
            imagem = pygame.transform.scale(imagem, (imagem.get_width() + 6, imagem.get_height() // 2))
        destino = imagem.get_rect(midbottom=(self.rect.centerx - camera_x, self.rect.bottom + offset_y))
        tela.blit(imagem, destino)
