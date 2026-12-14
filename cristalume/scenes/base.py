"""Classe base de todas as cenas (telas) do jogo."""


class Cena:
    def __init__(self, jogo):
        self.jogo = jogo
        self.assets = jogo.assets

    def tratar_evento(self, evento):
        pass

    def atualizar(self, dt):
        pass

    def desenhar(self, tela):
        raise NotImplementedError
