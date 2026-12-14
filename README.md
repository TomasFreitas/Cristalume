<div align="center">

# 💎 Cristalume

**Um jogo de plataforma 2D fofinho, em pixel art, feito com Python e Pygame.**

[![Jogar agora](https://img.shields.io/badge/▶_JOGAR_AGORA-no_navegador-eb559b?style=for-the-badge)](https://tomasfreitas.github.io/Cristalume/)

![Python](https://img.shields.io/badge/Python-3.10+-3776AB?logo=python&logoColor=white)
![pygame-ce](https://img.shields.io/badge/pygame--ce-2.5+-7fbf4f)

[![Menu do Cristalume](docs/screenshots/menu.png)](https://tomasfreitas.github.io/Cristalume/)

</div>

Em uma floresta rosa encantada, a **Twiggy** coleta diamantes mágicos, desvia de espinhos, buracos e inimigos, atravessa o portal da fase 1 e chega ao **Altar do Cristal**, o objetivo final da fase 2.

| Fase 1 | Fase 2 |
| :---: | :---: |
| ![Fase 1](docs/screenshots/fase-1.png) | ![Fase 2](docs/screenshots/fase-2.png) |

## Como jogar

**No navegador:** abra **[tomasfreitas.github.io/Cristalume](https://tomasfreitas.github.io/Cristalume/)**, espere carregar e clique na tela para começar. É preciso teclado.

**No computador** (Python 3.10+):

```sh
git clone https://github.com/TomasFreitas/Cristalume.git
cd Cristalume
python -m venv .venv
.venv\Scripts\activate          # Windows
# source .venv/bin/activate     # Linux e macOS
pip install -r requirements.txt
python main.py
```

## Controles

| Ação | Teclas |
| :---- | :---- |
| Mover | `A` / `D` ou setas esquerda / direita |
| Pular | `Espaço`, seta para cima ou `W` |
| Descer de uma plataforma | `S` ou seta para baixo |
| Voltar ao menu | `Esc` |
| Ligar/desligar música | `M` |
| Botões | Mouse (ou `Enter` nos menus) |

## Regras

- Tocar em espinho ou cair em buraco tira uma vida.  
- Ao perder uma vida, o jogador renasce no início do trecho de chão onde estava, com 1,5 s de invencibilidade.  
- Fase 1: coletar 7 diamantes e entrar no portal, que leva à fase 2.  
- Fase 2: coletar 9 diamantes e chegar ao Altar do Cristal: os diamantes voam até o cristal, ele acende, sobe um feixe de luz e vem a tela de Parabéns.  
- Começa com 3 vidas. Corações coletáveis dão +1 vida (máximo 5) e as vidas passam de uma fase para a outra. Derrota: perder todas, com opção de tentar a mesma fase de novo.  
- Dinâmicas: inimigo Gum Bot que patrulha (pise em cima para derrotar; encostar de lado tira vida), cogumelo-mola que lança para o alto e plataformas móveis lilás, horizontais e verticais, que carregam a personagem.  
- Nas telas finais é possível jogar novamente ou voltar ao menu.

## Estrutura do projeto

```
main.py                    ponto de entrada
tools/gerar_musica.py      gera assets/musica/*.wav (só desenvolvimento; usa numpy)
tools/build_web.py         gera a versão web (GitHub Pages)
tools/analisar_fase.py     simula a física e confere se cada fase é possível (diamantes, saída, pulos pelo chão)
cristalume/
  settings.py              constantes: tela, física, regras, cores
  level_data.py            fases em ASCII + lista FASES (meta de cada uma)
  jogo.py                  classe Jogo: janela, game loop, troca de cenas
  assets.py                sprites (pixel art), sons e fontes gerados por código
  fundo.py                 céu em camadas + 3 faixas de colinas com árvores (profundidade)
  musica.py                trilha sonora em loop (menu e fase), tecla M
  fonte.py                 fonte pixel art em escalas inteiras
  logo.py                  logo animado CRISTALUME
  ui.py                    Botao (formato de gema), faixa, Hud e funções de texto
  entities/
    jogador.py             movimento, pulo, gravidade, colisões
    bloco.py               hitbox dos sólidos (chão e plataformas)
    cristal.py             item coletável
    vida_extra.py          coração de vida extra
    inimigo.py             Gum Bot (patrulha)
    mola.py                cogumelo-mola
    plataforma_movel.py    plataforma que vai e volta
    espinho.py             obstáculo
    portal.py              saída da fase 1
    altar.py               Altar do Cristal (objetivo final)
  scenes/
    base.py                classe Cena (interface comum)
    menu.py                menu principal
    fase.py                fase: mapa, regras, câmera, HUD
    fim.py                 tela de Game Over
    final.py               tela de Parabéns com confete
```

## Decisões de arquitetura

**Cenas.** Toda tela herda de `Cena` e implementa `tratar_evento`, `atualizar(dt)` e `desenhar(tela)`. A classe `Jogo` guarda só a cena atual e a troca com `mudar_cena("menu" | "fase" | "fim")`. Isso equivale aos *layouts* do Construct 3.

**Mapa em ASCII.** A fase é uma lista de strings em `level_data.py`, um caractere por tile (`#` chão, `=` plataforma, `C` cristal, `^` espinho, `P` jogador, `O` portal). Criar uma fase nova é editar texto, sem mexer em código.

**Física do jogador.** Feita à mão em `entities/jogador.py`, com colisão por eixo separado (primeiro X, depois Y) contra os `Bloco`s:

- gravidade e velocidade de queda máxima;  
- altura de pulo variável (soltar a tecla corta o salto);  
- *coyote time* (0,10 s para pular logo após sair da borda);  
- *jump buffer* (0,12 s para pular logo antes de aterrissar);  
- invencibilidade temporária após renascer.

**Plataformas unilaterais.** As plataformas flutuantes (fixas e móveis) são atravessadas por baixo e pela lateral e só seguram quem cai em cima delas (`Bloco.unilateral`). Isso permite várias camadas de plataformas sem bloquear os pulos pelo chão. A tecla ↓ desce atravessando a plataforma.

**Grupos de sprites.** `solidos`, `cristais` e `espinhos` são `pygame.sprite.Group`. A coleta usa `spritecollide(..., dokill=True)`; o dano usa `spritecollideany`.

**Otimização.**

- Chão, plataformas e espinhos são desenhados uma única vez numa `Surface` grande (camada estática); por frame é só um `blit` na posição da câmera.  
- Sprites, tiles e sons são gerados uma única vez em `Assets`.  
- Movimento baseado em `dt` (limitado a 0,05 s), então a velocidade não depende do FPS.  
- Parallax do fundo usa padrão repetido com módulo, sem listas gigantes.

**Assets.** A Twiggy vem de spritesheets CC0 (`assets/twiggy/`), fatiadas em frames por `Assets._criar_sprites_jogador`. O cenário vem do pack Pastel 16x (`assets/pastel/`), montado por nine-slice em `Assets.criar_bloco_terreno` e `criar_plataforma`. Cristais, céu, nuvens, corações e HUD são desenhados por código, os efeitos sonoros são ondas quadradas sintetizadas no código, e a música (`assets/musica/menu.wav` e `fase.wav`) é composta e sintetizada pelo script `tools/gerar_musica.py`, sem material de terceiros.

## Requisitos do GDD

| Requisito | Onde |
| :---- | :---- |
| Menu inicial com botão "Jogar" | `scenes/menu.py` |
| Fase jogável com cenário e plataformas | `scenes/fase.py`, `level_data.py` |
| Movimento e pulo | `entities/jogador.py` |
| Cristais e contador | `entities/cristal.py`, `ui.py` (`Hud`) |
| Obstáculos e 3 vidas | `entities/espinho.py`, `CenaFase._perder_vida` |
| Vitória, derrota e reinício | `scenes/fim.py` |
| Efeitos sonoros (pulo, cristal, fase concluída) | `assets.py` |

&nbsp;

## Créditos

| Material | Autor | Licença |
| :--- | :--- | :--- |
| Twiggy e Gum Bot (*Sprite Pack 3*) | GrafxKid | CC0 |
| Terreno, plataformas e árvores (*Pastel 16x*, recolorido por código) | Khang | CC0 |
| Céu em camadas (*Free Sky with Clouds*, "Clouds 2") | Craftpix | [Craftpix](https://craftpix.net/file-licenses/) |
| Fonte *Pixelify Sans* | The Pixelify Sans Project Authors | [OFL 1.1](assets/fonte/LICENSE_OFL_PixelifySans.txt) |
| Música e efeitos sonoros | sintetizados por código (`tools/gerar_musica.py`) | |

## Documentação

- [Roteiro de apresentação](docs/roteiro-apresentacao.md)

## Versão web

A versão jogável é gerada com [pygbag](https://github.com/pygame-web/pygbag) e publicada no branch `gh-pages`:

```sh
pip install pygame-ce pygbag soundfile
python tools/build_web.py       # saída em build/web
```
