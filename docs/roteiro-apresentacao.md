# Roteiro de apresentação: Cristalume

Tempo sugerido: 7 a 8 minutos. Deixar o projeto aberto no VS Code (árvore de pastas visível) e o jogo pronto para rodar com `python main.py`.

Abas para deixar abertas: `jogo.py`, `scenes/fase.py`, `entities/jogador.py`, `level_data.py`, `entities/bloco.py`, `assets.py`, `tools/analisar_fase.py`.

---

## 1. Abertura (40 s)

"Meu jogo se chama **Cristalume**. É um plataforma 2D em pixel art, feito em **Pygame**. Em uma floresta encantada, a Twiggy precisa coletar diamantes mágicos, desviar de espinhos, buracos e inimigos e chegar ao final de duas fases. O público é de crianças e adolescentes, então escolhi um visual fofinho, com rosa, lilás e menta."

- Engine: Pygame (Python), usando a variante pygame-ce.
- Duas fases, menu inicial, tela de Game Over e tela de vitória.

## 2. Demonstração do jogo (1 min 30)

1. Menu: mostrar o logo animado, a Twiggy e o Gum Bot correndo ao fundo, e clicar em **Jogar**. Comentar que a música muda do menu para a fase (tecla **M** silencia).
2. Fase 1: andar, pular, pegar um diamante (contador no HUD), subir numa plataforma e descer com a seta para baixo.
3. Pisar num Gum Bot de cima (derrota) e encostar de lado em outro (perde vida).
4. Usar o cogumelo-mola e pegar o coração de vida extra.
5. Mostrar o portal fechado (aviso "Faltam N diamantes") e depois aberto, passando para a fase 2.
6. Fase 2: mostrar a plataforma móvel carregando a personagem e o altar com os marcadores.
7. Chegar ao altar com os diamantes: eles voam até o cristal, o cristal acende, sobe o feixe de luz e vem a tela de Parabéns.
8. Se der tempo, perder as vidas de propósito para mostrar o Game Over.

## 3. Organização do projeto (1 min): arquivos e cenas

Abrir a árvore de pastas:

- `scenes/`: cada tela do jogo é uma cena (menu, fase, game over, final). Todas herdam de `Cena` (`scenes/base.py`) e têm os mesmos três métodos: `tratar_evento`, `atualizar(dt)` e `desenhar`. É o equivalente aos layouts do Construct 3.
- `entities/`: um arquivo por tipo de objeto (jogador, bloco, cristal, espinho, inimigo, mola, plataforma móvel, portal, altar, vida extra).
- `settings.py`: todas as constantes (tela, física, cores, regras). Nenhum número "mágico" solto no código.
- `jogo.py`: classe `Jogo` com o game loop e a troca de cenas por `mudar_cena("menu" | "fase" | "fim" | "final")`.
- `level_data.py`: as fases desenhadas em texto.
- `assets/`: sprites, fonte, música e as licenças de cada pacote usado.

Mostrar em `jogo.py` o método `executar` (loop com `dt`) e `mudar_cena`.

## 4. Lógica e legibilidade do código (1 min 30)

- Abrir `scenes/fase.py` e mostrar `atualizar`: ele se lê como uma lista de passos, cada um em um método curto (`_atualizar_moveis`, `_coletar_cristais`, `_coletar_vidas`, `_checar_molas`, `_checar_inimigos`, `_checar_perigos`, `_checar_saida`).
- Abrir `level_data.py`: as fases são listas de strings, um caractere por tile (`#` chão, `=` plataforma, `C` diamante, `^` espinho, `G` inimigo, `S` mola, `H` vida extra, `M`/`V` plataformas móveis, `O` portal, `F` altar). Para criar ou alterar uma fase, basta editar o texto, sem mexer no código.
- Mostrar `FASES` no fim do arquivo: cada fase tem nome, mapa e a meta de diamantes.
- Nomes em português e métodos pequenos, com uma responsabilidade cada.

## 5. Jogador e física (2 min): arquitetura do jogador e colisões

Como o Pygame não traz um motor de física pronto, eu implementei a física do jogador à mão. Abrir `entities/jogador.py`:

- `_aplicar_gravidade`: gravidade, velocidade máxima de queda e **altura de pulo variável** (soltar a tecla cedo corta o salto).
- `_processar_pulo`: **coyote time** (0,10 s para pular logo depois de sair da borda) e **jump buffer** (0,12 s para apertar o pulo um pouco antes de pousar). É o que faz o pulo parecer justo.
- `_mover_x` e `_mover_y`: colisão por **eixos separados**, primeiro X e depois Y, que é o padrão para plataforma baseada em tiles.
- `_escorregar_da_quina`: se o centro do corpo já passou da borda do chão, a personagem escorrega e cai, em vez de ficar "pendurada" só com a ponta do pé.
- `quicar`: impulso usado pela mola e pelo pisão em inimigos.

Abrir `entities/bloco.py` e `_segura` no jogador:

- **Plataformas unilaterais**: as plataformas flutuantes são atravessadas por baixo e pela lateral e só seguram quem cai em cima. Com isso dá para ter várias camadas de plataforma sem bloquear os pulos no chão. A seta para baixo desce atravessando.
- **Plataformas móveis** (`entities/plataforma_movel.py`): vão e voltam e carregam a personagem. A fase move as plataformas primeiro (`_atualizar_moveis`) e depois move o jogador junto.

Colisões com itens e perigos usam `pygame.sprite.Group`: `spritecollide` para coleta e `spritecollideany` para espinhos. No inimigo (`entities/inimigo.py`), `_deve_virar` olha um pouco à frente e vira ao achar parede, espinho ou falta de chão.

## 6. Otimização e limites (1 min)

- Em `CenaFase._carregar_mapa`, o terreno, as plataformas, os espinhos, as árvores e a decoração são desenhados **uma única vez** em uma Surface grande (camada estática). Em cada frame é um único `blit`.
- `_agrupar_retangulos` junta tiles iguais em retângulos para montar o terreno com poucas imagens.
- Sprites, tiles e fontes são criados uma vez em `Assets`.
- Todo movimento usa `dt` (limitado a 0,05 s), então a velocidade não depende do FPS.
- O fundo (`fundo.py`) é pré-renderizado e repete sem emenda; só desliza com o parallax.
- O jogo roda a cerca de 2 a 5 ms por frame, bem abaixo dos 16 ms de um jogo a 60 FPS.

## 7. Cuidado com o design das fases (45 s)

"Para ter certeza de que as fases funcionam, escrevi uma ferramenta de teste, `tools/analisar_fase.py`. Ela simula a personagem com a mesma física do jogo, testa os pulos possíveis a partir de cada ponto e confere se todos os diamantes, corações e a saída são alcançáveis, e se cada espinho e cada buraco dá para passar pelo chão com folga."

Mostrar a saída do script no terminal, se houver tempo.

## 8. Arte, áudio e créditos (45 s)

- **Personagem e inimigo:** Twiggy e Gum Bot, do *Sprite Pack 3* de GrafxKid (CC0).
- **Cenário:** terreno, plataformas e árvores do pacote *Pastel 16x* de Khang (CC0), recoloridos por código para o tom rosa; céu em camadas do pacote *Free Sky with Clouds* (Craftpix).
- **Fonte:** Pixelify Sans (licença OFL).
- **Cristais, espinhos, mola, portal, altar, logo, HUD e botões:** desenhados em pixel art por código.
- **Música e efeitos sonoros:** sintetizados por código. As duas trilhas vêm do script `tools/gerar_musica.py`.
- As licenças de cada pacote estão dentro da pasta `assets/`.

## 9. Fechamento (30 s)

"O Cristalume cumpre os requisitos do projeto: menu inicial, duas fases jogáveis, movimento e pulo, diamantes com contador, sistema de vidas, obstáculos e inimigos, condição de vitória e de derrota, reinício e efeitos sonoros. Como evolução, daria para criar novas fases só editando o `level_data.py`."

---

## Perguntas prováveis

**Por que não usou a física pronta da engine?**
O Pygame não tem motor de física embutido. Fiz a física do jogador à mão, com colisão por eixos separados, que é o padrão para plataforma baseada em tiles.

**Como adiciono uma fase nova?**
Crio outra lista de strings em `level_data.py` e acrescento uma entrada em `FASES` com o nome, o mapa e a meta de diamantes.

**O que acontece quando o jogador cai ou toca num espinho?**
`_checar_perigos` detecta a queda (passou da altura do mapa) ou o toque no espinho. `_perder_vida` tira uma vida e a personagem renasce no início do trecho de chão onde estava, com 1,5 s de invencibilidade. Sem vidas, vai para o Game Over.

**Como funciona o portal e o altar?**
Os dois são a saída da fase. Eles só abrem quando o jogador coleta a meta de diamantes (`CenaFase._coletar_cristais`). O portal leva à próxima fase e o altar dispara a celebração final.

**Como as vidas funcionam?**
Começa com 3, e os corações coletáveis dão +1 até o máximo de 5. As vidas passam de uma fase para a outra.

**Onde mudo a dificuldade?**
Em `settings.py` (velocidade, gravidade, vidas), na meta de cada fase em `FASES` e no desenho dos mapas em `level_data.py`.

**Por que usou pygame-ce?**
É uma versão mantida pela comunidade, compatível com `import pygame`. Algumas funções que usei, como `scale_by`, só existem nela.

## Checklist antes de apresentar

- [ ] Rodar `python main.py` e ganhar uma vez (fase 1 e fase 2)
- [ ] Volume ligado e testar a tecla M
- [ ] Projeto aberto com a árvore de pastas visível
- [ ] Abas abertas: `jogo.py`, `scenes/fase.py`, `entities/jogador.py`, `level_data.py`, `entities/bloco.py`, `assets.py`
- [ ] Terminal pronto para rodar `python tools/analisar_fase.py` (leva cerca de 1 minuto)
