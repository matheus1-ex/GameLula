# 🥊 Lule: Contra Todes

![Tela Inicial do Jogo](tela_inicio/print_jogo_tela_inicial.png)

Um jogo de ação estilo **Beat 'em Up Arcade 2D** desenvolvido em **Python** com **Pygame**, inspirado nos clássicos fliperamas de rolagem lateral (*side-scroller*).

---

## 🎮 Como Jogar (Executável Windows - Recomendado)

Não é necessário instalar Python ou bibliotecas extras para jogar no Windows. Siga os passos abaixo:

### 1. Abra a pasta `dist_nuitka`
Na raiz do projeto (ou após extrair o arquivo compactado), localize e abra a pasta **`dist_nuitka`**:

![Passo 1 - Abrir a pasta dist_nuitka](prints_tutorial/passo1.png)

### 2. Acesse a pasta `main.dist`
Dentro de `dist_nuitka`, entre na pasta **`main.dist`**:

![Passo 2 - Entrar na pasta main.dist](prints_tutorial/passo2.png)

### 3. Execute o jogo
Role até encontrar o aplicativo **`Lule_Contra_Todes.exe`** (com o ícone do jogo) e dê dois cliques para iniciar:

![Passo 3 - Executar Lule_Contra_Todes.exe](prints_tutorial/passo3.png)

> ⚠️ **Importante:** Não mova o `Lule_Contra_Todes.exe` para fora da pasta `main.dist`, pois ele depende das DLLs e pastas de recursos (`assets`, `tela_inicio`, `recordes`) que estão junto com ele. Se quiser criar um atalho na Área de Trabalho, clique com o botão direito no `.exe` → **Enviar para** → **Área de trabalho (criar atalho)**.

## 🛠️ Tecnologias Utilizadas

<p align="left">
  <img src="https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white" alt="Python" />
  <img src="https://img.shields.io/badge/Pygame-2.5+-2E8B57?style=for-the-badge&logo=python&logoColor=white" alt="Pygame" />
  <img src="https://img.shields.io/badge/Docker-2496ED?style=for-the-badge&logo=docker&logoColor=white" alt="Docker" />
  <img src="https://img.shields.io/badge/JSON-000000?style=for-the-badge&logo=json&logoColor=white" alt="JSON" />
  <img src="https://img.shields.io/badge/SDL2-17365D?style=for-the-badge&logo=simpledirectmedialayer&logoColor=white" alt="SDL2" />
</p>

* **Python 3.11:** Linguagem principal e lógica de estados, colisões e física 2D.
* **Pygame (SDL2):** Motor gráfico, renderização de sprites, câmera lateral infinita e mixer de áudio.
* **Docker:** Containerização completa do ambiente gráfico e dependências do sistema.
* **JSON:** Persistência local do ranking Top 5 de pontuações (`recordes/historico.json`).

---

## 🐳 Como Ativar e Rodar com Docker

### Pré-requisitos
* **Docker** instalado e em execução na máquina.

### Passo a passo

1. **Clone este repositório e acesse a pasta do projeto:**
   ```bash
   git clone [https://github.com/SEU-USUARIO/SEU-REPOSITORIO.git](https://github.com/SEU-USUARIO/SEU-REPOSITORIO.git)
   cd SEU-REPOSITORIO
   ```

2. **Construa a imagem Docker:**
   ```bash
   docker build -t lule-contra-todes .
   ```

3. **Execute o container de acordo com o seu sistema operacional:**

   * **Linux (X11):**
     ```bash
     xhost +local:docker

     docker run --rm -it \
       -e DISPLAY=$DISPLAY \
       -v /tmp/.X11-unix:/tmp/.X11-unix \
       --device /dev/snd \
       -v "$(pwd)/recordes:/app/recordes" \
       lule-contra-todes
     ```

   * **Windows (Docker Desktop + VcXsrv / XLaunch):**
     > *Certifique-se de iniciar o **XLaunch** marcando a opção **"Disable access control"** antes de executar o comando abaixo.*
     ```powershell
     docker run --rm -it `
       -e DISPLAY=host.docker.internal:0.0 `
       -v "${PWD}/recordes:/app/recordes" `
       lule-contra-todes
     ```

---

## ✨ Funcionalidades

* **Tela de Início Arcade:** Botão pixelado interativo (`JOGAR`) e menu de configurações.
* **Cenário Infinito com Parallax:** Câmera centralizada no jogador (`camera_x`) com repetição contínua do cenário urbano e nuvens dinâmicas.
* **Combate 2.5D (Y-Sorting):** Ordenação dinâmica de profundidade, hitboxes direcionais, *knockback* e animações dedicadas (`parado`, `caminhada`, `ataque` e `hit`).
* **Carregamento Dinâmico de Inimigos:** Detecção automática de novos inimigos numerados (`1`, `2`, `3`...) nas pastas de assets.
* **Drops Especiais:**
  * 🍺 **Cervejinha:** Recupera `+30` de vida.
  * 🥩 **Picanha:** Restaura `100%` da vida e ativa o **Modo Picanha** (2x dano, maior alcance e velocidade).
* **Áudio e Pausa Interativa:** Controle deslizante de volume em tempo real acessível na tela inicial, no HUD ou pela tecla `ESC`.
* **Ranking Top 5:** Salvamento automático das maiores pontuações.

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
├── Dockerfile                     # Configuração da imagem Docker
├── .dockerignore                  # Arquivos ignorados no build
├── requirements.txt               # Dependências Python
├── main.py                        # Código-fonte principal do jogo
├── README.md                      # Documentação do projeto
├── tela_inicio/
│   ├── tela_inicio.jpg            # Arte da tela inicial
│   └── print_jogo_tela_inicial.png             # Captura de tela exibida no README
├── icones/
│   ├── icone_audio.png            # Ícone do controle de volume
│   └── icone_config.png           # Ícone de configurações/pausa
├── recordes/
│   └── historico.json             # Banco local com o Top 5 recordes
└── assets/
    ├── cenario/
    ├── drops/
    ├── fontes/
    ├── nuvens/
    ├── personagem/
    ├── inimigos/
    └── sounds/
```
