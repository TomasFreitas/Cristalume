"""Constantes globais do jogo. Todo "número mágico" fica aqui."""

# Tela
LARGURA = 960
ALTURA = 540
FPS = 60
TITULO = "Cristalume"

# Mapa
TILE = 48

# Escala única da arte do mundo: 1 pixel de arte = 2 px de tela.
# Personagem e cenário usam a MESMA escala, assim o traço dos contornos combina.
ESCALA_MUNDO = 2

# Plataformas flutuantes: espessura da hitbox (px) = 14 px de arte x escala
ALTURA_PLATAFORMA = 28

# Física do jogador (pixels e segundos)
VELOCIDADE_JOGADOR = 280
GRAVIDADE = 2200
FORCA_PULO = 800
VELOCIDADE_QUEDA_MAX = 1000
TEMPO_COYOTE = 0.10        # tolerância para pular logo após sair da borda
TEMPO_BUFFER_PULO = 0.12   # tolerância para apertar pulo antes de aterrissar
TEMPO_INVENCIVEL = 1.5     # segundos de invencibilidade após renascer

# Dinâmicas da fase
FORCA_MOLA = 1150            # impulso do cogumelo-mola
FORCA_PISAO = 520            # quicadinha ao pisar num inimigo
VELOCIDADE_INIMIGO = 60
VELOCIDADE_PLATAFORMA = 70

# Regras
VIDAS_INICIAIS = 3
VIDAS_MAXIMAS = 5   # corações de vida extra não passam disso; as vidas seguem de uma fase para a outra

# Cores (tema fofinho: céu lilás, floresta menta, detalhes rosa)
COR_GRAMA = (255, 165, 205)
COR_GRAMA_ESCURA = (235, 120, 175)
COR_TERRA = (190, 115, 150)
COR_TERRA_ESCURA = (160, 88, 125)
COR_CRISTAL = (255, 90, 165)
COR_CRISTAL_BRILHO = (255, 215, 235)
COR_PORTAL = (190, 100, 255)
COR_PORTAL_BRILHO = (120, 140, 255)
COR_ESPINHO = (115, 55, 185)      # roxo escuro: contrasta com o rosa
COR_TEXTO = (255, 255, 255)
COR_TEXTO_SOMBRA = (150, 50, 110)
COR_TITULO = (255, 255, 255)
COR_BOTAO = (235, 85, 155)
COR_BOTAO_HOVER = (255, 130, 190)
COR_VITORIA = (255, 240, 120)
COR_DERROTA = (170, 40, 110)
