"""Analisa se as fases fazem sentido: o que é alcançável e onde ficam os inimigos.

Simula a personagem com a MESMA física do jogo (gravidade, pulo variável, quina,
mola) testando todos os pulos possíveis a partir de cada ponto onde ela pode ficar
em pé (busca em largura). Ignora inimigos (assume que o jogador os derrota ou
desvia) e trata espinhos como letais.

Plataformas móveis são simuladas no tempo (posição por instante, e carregam o jogador).

Uso (na raiz do projeto):  .venv/bin/python tools/analisar_fase.py
"""
import sys
from collections import deque
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from cristalume.level_data import FASES  # noqa: E402
from cristalume.settings import *  # noqa: E402,F403

DT = 1 / 60
LARGURA_J, ALTURA_J = 28, 48          # hitbox da Twiggy (entities/jogador.py)
PASSO_X = 5                           # resolução (px) dos pontos em pé


def retangulo(x, y, w, h, uni=False):
    return (x, y, x + w, y + h, uni)  # (esq, topo, dir, base, unilateral)


def colide(a, b):
    return a[0] < b[2] and a[2] > b[0] and a[1] < b[3] and a[3] > b[1]


class Mundo:
    def __init__(self, mapa):
        self.mapa = mapa
        self.linhas, self.colunas = len(mapa), len(mapa[0])
        self.largura = self.colunas * TILE
        self.altura = self.linhas * TILE
        self.solidos, self.espinhos, self.molas = [], [], []
        self.cristais, self.vidas, self.inimigos = [], [], []
        self.moveis = []
        self.spawn = self.saida = None
        self._ler()
        self.por_coluna = {}
        for r in self.solidos:
            for c in range(int(r[0] // TILE), int((r[2] - 1) // TILE) + 1):
                self.por_coluna.setdefault(c, []).append(r)

    def _ler(self):
        m = self.mapa
        for y, linha in enumerate(m):
            x = 0
            while x < self.colunas:
                simbolo = linha[x]
                if simbolo == "#":
                    self.solidos.append(retangulo(x * TILE, y * TILE, TILE, TILE))
                elif simbolo == "=":
                    fim = x
                    while fim + 1 < self.colunas and linha[fim + 1] == "=":
                        fim += 1
                    self.solidos.append(retangulo(x * TILE, y * TILE, (fim - x + 1) * TILE, ALTURA_PLATAFORMA, True))
                    x = fim
                elif simbolo == "^":
                    self.espinhos.append(retangulo(x * TILE + 6, (y + 1) * TILE - 26, TILE - 12, 26))
                elif simbolo == "S":
                    self.molas.append(retangulo(x * TILE + TILE // 2 - 20, (y + 1) * TILE - 32, 40, 32))
                elif simbolo == "C":
                    self.cristais.append((x, y, retangulo(x * TILE + 10, y * TILE + 10, 28, 28)))
                elif simbolo == "H":
                    self.vidas.append((x, y, retangulo(x * TILE + 10, y * TILE + 10, 28, 28)))
                elif simbolo == "G":
                    self.inimigos.append((x, y))
                elif simbolo in "MV":  # M anda para a direita, V sobe (alcance 2 tiles, igual ao jogo)
                    self.moveis.append((simbolo, x * TILE, y * TILE))
                elif simbolo == "P":
                    self.spawn = (x * TILE + TILE // 2 - LARGURA_J // 2, (y + 1) * TILE - ALTURA_J)
                elif simbolo == "O":
                    self.saida = retangulo(x * TILE, (y - 1) * TILE, TILE, 2 * TILE)
                elif simbolo == "F":
                    self.saida = retangulo(x * TILE, (y + 1) * TILE - 128, 2 * TILE, 128)   # Altar do Cristal
                x += 1

    def moveis_em(self, t):
        """Retângulos das plataformas móveis no instante t (onda triangular, como PlataformaMovel)."""
        alcance = 2 * TILE
        p = (VELOCIDADE_PLATAFORMA * t) % (2 * alcance)
        prog = p if p <= alcance else 2 * alcance - p
        saida = []
        for tipo, x0, y0 in self.moveis:
            if tipo == "M":
                saida.append(retangulo(round(x0 + prog), y0, 2 * TILE, ALTURA_PLATAFORMA, True))
            else:
                saida.append(retangulo(x0, round(y0 - prog), 2 * TILE, ALTURA_PLATAFORMA, True))
        return saida

    def proximos(self, esq, dir_):
        achados = []
        for c in range(int(esq // TILE) - 1, int(dir_ // TILE) + 2):
            achados.extend(self.por_coluna.get(c, ()))
        return achados


class Jogador:
    """Réplica enxuta de entities/jogador.py (mesma ordem: pulo, gravidade, eixo X, eixo Y)."""

    def __init__(self, x, y, vx=0.0, vy=0.0, externo=False):
        self.x, self.y, self.vy, self.externo = float(x), float(y), vy, externo
        self.no_chao = False

    def rect(self):
        return (round(self.x), round(self.y), round(self.x) + LARGURA_J, round(self.y) + ALTURA_J)


def passo(mundo, j, direcao, segurando, tocados, t):
    """Avança 1 frame no instante t. Retorna False se morreu (espinho ou queda)."""
    antes, agora = mundo.moveis_em(t - DT), mundo.moveis_em(t)
    if j.no_chao:   # a plataforma móvel carrega quem está em cima dela
        r0 = j.rect()
        for a, b in zip(antes, agora):
            if r0[3] == a[1] and r0[2] > a[0] and r0[0] < a[2]:
                j.x += b[0] - a[0]
                j.y += b[1] - a[1]
    vx = direcao * VELOCIDADE_JOGADOR
    if j.vy >= 0:
        j.externo = False
    fator = 2.2 if (j.vy < 0 and not segurando and not j.externo) else 1.0
    j.vy = min(j.vy + GRAVIDADE * fator * DT, VELOCIDADE_QUEDA_MAX)
    # eixo X
    j.x = max(0, min(j.x + vx * DT, mundo.largura - LARGURA_J))
    r = j.rect()
    for b in mundo.proximos(r[0], r[2]) + agora:
        if colide(r, b) and not b[4]:   # unilaterais não barram pela lateral
            j.x = b[0] - LARGURA_J if vx > 0 else b[2]
            r = j.rect()
    # eixo Y
    j.no_chao = False
    base_antes = j.rect()[3]
    j.y += j.vy * DT
    r = j.rect()
    cols = [b for b in mundo.proximos(r[0], r[2]) + agora
            if colide(r, b) and (not b[4] or (j.vy > 0 and base_antes <= b[1] + 2))]
    centro = (r[0] + r[2]) / 2
    if j.vy > 0 and cols and not any(b[0] <= centro <= b[2] for b in cols):
        b = min(cols, key=lambda b: abs((b[0] + b[2]) / 2 - centro))   # escorrega da quina
        j.x = b[0] - LARGURA_J if centro < b[0] else b[2]
    else:
        for b in cols:
            if j.vy > 0:
                j.y = b[1] - ALTURA_J
                j.no_chao = True
            elif j.vy < 0:
                j.y = b[3]
            j.vy = 0
    r = j.rect()
    for mola in mundo.molas:
        if j.vy > 0 and colide(r, mola) and r[3] <= mola[1] + 24:
            j.vy, j.externo, j.no_chao = -FORCA_MOLA, True, False
    if any(colide(r, e) for e in mundo.espinhos) or r[1] > mundo.altura + 100:
        return False
    tocados.add(r)  # (guardado para testar coletáveis depois)
    return True


PASSO_T = 0.1


def perto_de_movel(mundo, x, y):
    return any(abs(x - x0) < 7 * TILE and abs(y - y0) < 6 * TILE for _, x0, y0 in mundo.moveis)


def explorar(mundo):
    periodo = round(2 * 2 * TILE / VELOCIDADE_PLATAFORMA / PASSO_T)   # fases de 0,1 s no ciclo da plataforma
    inicio = Jogador(*mundo.spawn)
    for _ in range(120):
        passo(mundo, inicio, 0, False, set(), 0.0)
        if inicio.no_chao:
            break

    def chave(j, fase):
        return (round(j.x / PASSO_X), round(j.y), fase if perto_de_movel(mundo, j.x, j.y) else 0)

    vistos = {chave(inicio, 0): (inicio.x, inicio.y, 0)}
    fila = deque([(inicio.x, inicio.y, 0)])
    tocados = set()

    def registrar(j, t):
        fase = round(t / PASSO_T) % periodo
        k = chave(j, fase)
        if k not in vistos:
            vistos[k] = (j.x, j.y, fase)
            fila.append((j.x, j.y, fase))

    while fila:
        x, y, fase = fila.popleft()
        t0 = fase * PASSO_T
        # esperar 0,1 s parado (só importa perto de plataformas móveis)
        if perto_de_movel(mundo, x, y):
            j = Jogador(x, y)
            j.no_chao = True
            t = t0
            vivo = True
            for _ in range(6):
                t += DT
                vivo = passo(mundo, j, 0, False, tocados, t)
            if vivo and j.no_chao:
                registrar(j, t)
        # andar 1 frame para cada lado (e continuar caindo, se sair da borda)
        for d in (-1, 1):
            j = Jogador(x, y)
            j.no_chao = True
            t, vivo = t0, True
            for f in range(90):
                t += DT
                vivo = passo(mundo, j, d if f == 0 else 0, False, tocados, t)
                if not vivo or j.no_chao:
                    break
            if vivo and j.no_chao:
                registrar(j, t)
        # pular: 3 direções x 3 tempos de tecla pressionada
        for d in (-1, 0, 1):
            for segurar in (4, 10, 60):
                j = Jogador(x, y, vy=-FORCA_PULO)
                t, vivo = t0, True
                for f in range(150):
                    t += DT
                    vivo = passo(mundo, j, d, f < segurar, tocados, t)
                    if not vivo or (j.no_chao and f > 2):
                        break
                if vivo and j.no_chao:
                    registrar(j, t)
    return vistos, tocados


def relatorio(nome, mundo, vistos, tocados):
    print(f"\n=== {nome}: {mundo.colunas} colunas, {len(vistos)} pontos alcançáveis ===")
    # aproximação: o jogador "toca" um item se algum ponto em pé, ou voo, o alcança.
    # Para itens no ar, simulamos pulos a partir de cada ponto em pé.
    def alcanca(alvo):
        for (x, y, _f) in vistos.values():
            r = (x, y, x + LARGURA_J, y + ALTURA_J)
            if colide(r, alvo):
                return True
        for r in tocados:
            if colide(r, alvo):
                return True
        return False

    def lista(titulo, itens):
        ruins = [(x, y) for x, y, rect in itens if not alcanca(rect)]
        print(f"{titulo}: {len(itens) - len(ruins)}/{len(itens)} alcançáveis" + (f"  INALCANÇÁVEIS (col,linha): {ruins}" if ruins else ""))
        return ruins

    lista("Diamantes", mundo.cristais)
    lista("Corações de vida", mundo.vidas)
    print("Saída alcançável:", "sim" if alcanca(mundo.saida) else "NÃO")
    # inimigos: o jogador chega perto (mesmo chão, a até 3 tiles)?
    for (cx, cy) in mundo.inimigos:
        pe_y = (cy + 1) * TILE - ALTURA_J
        perto = [x for (x, y, _f) in vistos.values() if abs(y - pe_y) < 2 and abs(x - cx * TILE) <= 4 * TILE]
        estado = "no caminho" if perto else "INALCANÇÁVEL (enfeite)"
        print(f"  inimigo col {cx:3d}: {estado}")


def obstaculos_do_chao(mapa):
    """Grupos de espinhos e buracos no nível do chão: (nome, coluna_esq, coluna_dir)."""
    linha_chao = min(i for i, l in enumerate(mapa) if "#" in l)
    chao, ar = mapa[linha_chao], mapa[linha_chao - 1]
    grupos = []
    for nome, marcado in (("espinhos", [c for c, ch in enumerate(ar) if ch == "^"]),
                          ("buraco", [c for c, ch in enumerate(chao) if ch != "#"])):
        atual = []
        for c in marcado:
            if atual and c - atual[-1] > (2 if nome == "espinhos" else 1):
                grupos.append((nome, atual[0], atual[-1]))
                atual = []
            atual.append(c)
        if atual:
            grupos.append((nome, atual[0], atual[-1]))
    return sorted(grupos, key=lambda g: g[1]), linha_chao


JANELA_MINIMA = 40   # px de margem para decolar: abaixo disso o salto exige precisão demais


def travessias(mundo, mapa):
    """Testa se dá para passar cada obstáculo PELO CHÃO (sem usar plataformas).

    Mede a janela de decolagem: quantos px de chão antes do obstáculo permitem
    um pulo que atravessa. Janela pequena = difícil demais.
    """
    grupos, linha_chao = obstaculos_do_chao(mapa)
    chao_y = linha_chao * TILE - ALTURA_J
    print("Travessia pelo chão (janela de decolagem):")
    for nome, c0, c1 in grupos:
        esq, dir_ = c0 * TILE, (c1 + 1) * TILE
        janela = 0
        for x in range(esq - 260, esq, 2):
            if x < 0:
                continue
            for segurar in (10, 60):
                j = Jogador(x, chao_y, vy=-FORCA_PULO)
                t, vivo = 0.0, True
                for f in range(150):
                    t += DT
                    vivo = passo(mundo, j, 1, f < segurar, set(), t)
                    if not vivo or (j.no_chao and f > 2):
                        break
                if vivo and j.no_chao and j.x > dir_:
                    janela += 2
                    break
        ponte = nome == "buraco" and (c1 - c0 + 1) >= 3
        if janela >= JANELA_MINIMA:
            veredito = f"OK ({janela} px de margem)"
        elif ponte and janela == 0:
            veredito = "precisa da plataforma móvel (intencional)"
        elif janela > 0:
            veredito = f"APERTADO ({janela} px de margem)"
        else:
            veredito = "BLOQUEADA"
        print(f"  {nome:8s} cols {c0:3d}-{c1:3d}: {veredito}")


if __name__ == "__main__":
    for config in FASES:
        mundo = Mundo(config["mapa"])
        vistos, tocados = explorar(mundo)
        relatorio(config["nome"], mundo, vistos, tocados)
        travessias(mundo, config["mapa"])
