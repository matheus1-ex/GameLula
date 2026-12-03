# 🥊 Lule: Contra Todes

Um jogo de ação estilo **Beat 'em Up Arcade 2D** desenvolvido em **Python** com **Pygame**, inspirado nos clássicos fliperamas de rolagem lateral (*side-scroller*).

---

## 🎮 Sobre o Jogo

Em **Lule: Contra Todes**, você controla o protagonista pelas ruas em um cenário infinito, enfrentando ondas progressivas de adversários com diferentes atributos, coletando itens que caem do céu e buscando bater o recorde local no ranking Top 5.

---

## ✨ Funcionalidades Implementadas

* **Tela de Início Arcade:** Arte dedicada com botão pixelado interativo (`JOGAR`) e acesso rápido às configurações.
* **Cenário Infinito com Parallax:** Sistema de câmera centralizada no jogador (`camera_x`) com repetição contínua do cenário urbano e nuvens dinâmicas em parallax no céu.
* **Sistema de Combate e Profundidade (Y-Sorting):**
  * Ordenação dinâmica de renderização pelo eixo Y para sensação real de profundidade no asfalto.
  * Hitboxes direcionais de ataque e empurrão (*knockback*) com animações dedicadas (`parado`, `caminhada`, `ataque` e `hit`).
  * Normalização automática de escala pelo maior eixo dos sprites para evitar distorções entre poses em pé e caídas.
* **Carregamento Dinâmico de Inimigos:** Arquitetura modular que detecta automaticamente novos inimigos numerados (`1`, `2`, `3`...) nas pastas de assets, com atributos próprios de vida, velocidade, dano e pontuação.
* **Drops Especiais do Céu:**
  * 🍺 **Cervejinha:** Recupera `+30` pontos de vida.
  * 🥩 **Picanha:** Restaura `100%` da vida e ativa o **Modo Picanha** (dobro de dano, maior alcance de golpe e aumento de velocidade por tempo limitado).
* **Sistema de Áudio e Pausa Interativa:**
  * Trilha sonora em loop contínuo e efeitos sonoros dedicados (soco, coleta de item e cliques de interface).
  * Janela modal de **Configurações / Pausa** acessível tanto na tela inicial quanto durante a partida (via ícone ou tecla `ESC`), com controle deslizante de volume em tempo real e indicador visual de mudo.
* **Ranking Top 5 Persistente:** Salva e exibe automaticamente as 5 maiores pontuações em `recordes/historico.json`.

---

## 🕹️ Controles

| Tecla / Ação | Função |
| :--- | :--- |
| **`W` `A` `S` `D`** ou **Setas** | Movimenta o personagem pelo cenário |
| **`Espaço`**, **`J`** ou **`Z`** | Desfere soco / ataque |
| **`ESC`** ou **Ícone de Engrenagem** | Pausa o jogo e abre o controle de volume |
| **`T`** | Gera um drop aleatório do céu (modo de teste) |
| **`R`** | Reinicia a partida na tela de *Fim de Jogo* |

---

## 📁 Estrutura do Projeto

```text
GameLula/
├── main.py                        # Código-fonte principal do jogo
├── README.md                      # Documentação do projeto
├── tela_inicio/
│   └── tela_inicio.jpg            # Arte da tela inicial
├── icones/
│   ├── icone_audio.png            # Ícone do controle de volume
│   └── icone_config.png           # Ícone de configurações/pausa
├── recordes/
│   └── historico.json             # Banco local com o Top 5 recordes
└── assets/
    ├── cenario/
    │   └── cenario(atualizado).png
    ├── drops/
    │   ├── cervejinha.png
    │   └── picanha.png
    ├── fontes/
    │   └── pixel.ttf
    ├── nuvens/
    │   └── n1.png ... n10.png
    ├── personagem/
    │   ├── caminhada/
    │   ├── hit/
    │   └── pose_luta/
    ├── inimigos/
    │   ├── caminhadas_inimigos/
    │   │   └── caminhada_inimigo1/
    │   ├── hits_inimigos/
    │   │   └── hits_inimigo1/
    │   └── poses_luta/
    │       └── pose_inimigo1/
    └── sounds/
        ├── sound_background/
        │   └── musica_fundo.mp3
        └── sounds effect/
            ├── efeito_sonoro_botao_clicado.mp3
            ├── efeito_sonoro_drop_equipado.mp3
            └── efeito_sonoro_soco.mp3
