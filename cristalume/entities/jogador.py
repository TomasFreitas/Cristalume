"""Jogador: movimento, pulo, gravidade e colisão com blocos sólidos.

A física é feita manualmente com colisão por eixo separado (primeiro X,
depois Y), que é a forma mais estável para jogos de plataforma em tiles.
"""
import pygame

from ..settings import *


class Jogador(pygame.sprite.Sprite):
    LARGURA = 28
    ALTURA = 48

    def __init__(self, midbottom, solidos, assets, limite_x):
        super().__init__()
        self.solidos = solidos
        self.assets = assets
        self.limite_x = limite_x

        self.rect = pygame.Rect(0, 0, self.LARGURA, self.ALTURA)
        self.rect.midbottom = midbottom
        self.pos = pygame.Vector2(self.rect.topleft)  # posição em float
        self.vel = pygame.Vector2(0, 0)

        self.no_chao = False
        self.olhando_direita = True
        self.tempo_coyote = 0.0
        self.buffer_pulo = 0.0
        self.invencivel = 0.0
        self.tempo_animacao = 0.0
        self.animacao = "parado"
        self.ignora_unilateral = 0.0  # > 0: atravessa plataformas para baixo (tecla baixo)
        self.impulso_externo = False  # mola/pisão: não aplica o corte de pulo curto
        self.comemorando = False  # pose de vitória no altar final

    # -- API usada pela fase ------------------------------------------------
    def pedir_pulo(self):
        """Chamado no evento de tecla; guarda a intenção por alguns ms."""
        self.buffer_pulo = TEMPO_BUFFER_PULO

    def mover_por(self, dx, dy):
        """Desloca o jogador (usado por plataformas móveis que o carregam)."""
        self.pos.x += dx
        self.pos.y += dy
        self.rect.topleft = (round(self.pos.x), round(self.pos.y))

    def quicar(self, forca):
        """Impulso vertical (mola ou pisão em inimigo)."""
        self.vel.y = -forca
        self.impulso_externo = True
        self.no_chao = False
        self.tempo_coyote = 0

    def renascer(self, midbottom):
        self.rect.midbottom = midbottom
        self.pos.update(self.rect.topleft)
        self.vel.update(0, 0)
        self.invencivel = TEMPO_INVENCIVEL

    def update(self, dt):
        teclas = pygame.key.get_pressed()
        self._ler_movimento(teclas)
        if self.no_chao and (teclas[pygame.K_s] or teclas[pygame.K_DOWN]):
            self.ignora_unilateral = 0.25  # desce atravessando a plataforma em que está
        self.ignora_unilateral = max(0.0, self.ignora_unilateral - dt)
        self._processar_pulo(dt, teclas)
        self._aplicar_gravidade(dt)
        self._mover_x(dt)
        self._mover_y(dt)
        self.invencivel = max(0.0, self.invencivel - dt)
        self.tempo_animacao += dt

    def desenhar(self, tela, camera_x, offset_y):
        if self.invencivel > 0 and int(self.invencivel * 12) % 2:
            return  # pisca enquanto invencível
        frames, fps = self.assets.jogador[self._nome_animacao()]
        imagem = frames[int(self.tempo_animacao * fps) % len(frames)]
        if not self.olhando_direita:
            imagem = pygame.transform.flip(imagem, True, False)
        destino = imagem.get_rect(midbottom=(self.rect.centerx - camera_x, self.rect.bottom + offset_y))
        tela.blit(imagem, destino)

    # -- entrada --------------------------------------------------------------
    def _ler_movimento(self, teclas):
        direita = teclas[pygame.K_d] or teclas[pygame.K_RIGHT]
        esquerda = teclas[pygame.K_a] or teclas[pygame.K_LEFT]
        direcao = int(direita) - int(esquerda)
        self.vel.x = direcao * VELOCIDADE_JOGADOR
        if direcao:
            self.olhando_direita = direcao > 0

    # -- pulo e gravidade -----------------------------------------------------
    def _processar_pulo(self, dt, teclas):
        self.tempo_coyote = TEMPO_COYOTE if self.no_chao else self.tempo_coyote - dt
        self.buffer_pulo -= dt
        if self.buffer_pulo > 0 and self.tempo_coyote > 0:
            self.vel.y = -FORCA_PULO
            self.buffer_pulo = 0
            self.tempo_coyote = 0
            self.no_chao = False
            self.assets.tocar("pulo")

    def _aplicar_gravidade(self, dt):
        segurando_pulo = teclas_pulo(pygame.key.get_pressed())
        # soltar o pulo cedo = salto mais curto (altura variável)
        if self.vel.y >= 0:
            self.impulso_externo = False
        fator = 2.2 if self.vel.y < 0 and not segurando_pulo and not self.impulso_externo else 1.0
        self.vel.y = min(self.vel.y + GRAVIDADE * fator * dt, VELOCIDADE_QUEDA_MAX)

    # -- colisões -------------------------------------------------------------
    def _mover_x(self, dt):
        self.pos.x += self.vel.x * dt
        self.pos.x = max(0, min(self.pos.x, self.limite_x - self.rect.width))
        self.rect.x = round(self.pos.x)
        for bloco in pygame.sprite.spritecollide(self, self.solidos, False):
            if bloco.unilateral:
                continue  # plataformas unilaterais não barram pela lateral
            if self.vel.x > 0:
                self.rect.right = bloco.rect.left
            elif self.vel.x < 0:
                self.rect.left = bloco.rect.right
            self.pos.x = self.rect.x

    def _mover_y(self, dt):
        self.no_chao = False
        base_antes = self.rect.bottom  # onde estavam os pés antes de mover
        self.pos.y += self.vel.y * dt
        self.rect.y = round(self.pos.y)
        colisoes = [b for b in pygame.sprite.spritecollide(self, self.solidos, False)
                    if self._segura(b, base_antes)]
        # Quina: se o CENTRO do corpo já passou da borda, não há apoio de verdade.
        # Em vez de "pousar" só com a pontinha do pé, a personagem escorrega e cai.
        if self.vel.y > 0 and colisoes and not any(b.rect.left <= self.rect.centerx <= b.rect.right for b in colisoes):
            self._escorregar_da_quina(colisoes)
            return
        for bloco in colisoes:
            if self.vel.y > 0:
                self.rect.bottom = bloco.rect.top
                self.no_chao = True
            elif self.vel.y < 0:
                self.rect.top = bloco.rect.bottom
            self.vel.y = 0
            self.pos.y = self.rect.y
        if not colisoes and self.vel.y >= 0:
            self._manter_no_chao()

    def _manter_no_chao(self):
        """Com muitos quadros por segundo a gravidade anda menos de 1 px por quadro e não
        chega a tocar o bloco. Sem esta checagem a animação alterna entre parada e queda."""
        for bloco in self.solidos:
            if (0 <= bloco.rect.top - self.rect.bottom <= 1
                    and bloco.rect.left <= self.rect.centerx <= bloco.rect.right
                    and not (bloco.unilateral and self.ignora_unilateral > 0)):
                self.rect.bottom = bloco.rect.top
                self.pos.y = self.rect.y
                self.vel.y = 0
                self.no_chao = True
                return

    def _segura(self, bloco, base_antes):
        """Bloco comum sempre segura. Unilateral só segura quem vinha caindo de cima dele."""
        if not bloco.unilateral:
            return True
        return self.vel.y > 0 and base_antes <= bloco.rect.top + 2 and self.ignora_unilateral <= 0

    def _escorregar_da_quina(self, colisoes):
        bloco = min(colisoes, key=lambda b: abs(b.rect.centerx - self.rect.centerx))
        if self.rect.centerx < bloco.rect.left:
            self.rect.right = bloco.rect.left
        else:
            self.rect.left = bloco.rect.right
        self.pos.x = self.rect.x

    # -- animação -------------------------------------------------------------
    def _nome_animacao(self):
        """Escolhe a animação pelo estado e reinicia o relógio ao trocar."""
        if self.comemorando:
            nome = "vitoria"
        elif self.invencivel > TEMPO_INVENCIVEL - 0.35:
            nome = "dano"  # logo após renascer
        elif not self.no_chao:
            nome = "pulo" if self.vel.y < 0 else "queda"
        elif self.vel.x != 0:
            nome = "correndo"
        else:
            nome = "parado"
        if nome != self.animacao:
            self.animacao = nome
            self.tempo_animacao = 0.0
        return nome


def teclas_pulo(teclas):
    return teclas[pygame.K_SPACE] or teclas[pygame.K_UP] or teclas[pygame.K_w]
