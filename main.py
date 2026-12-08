import pygame
import random
import sys
import os
import json

# --- CONFIGURAÇÕES GERAIS (PROPORÇÃO 2.5 : 1 DO SEU PROJETO) ---
LARGURA, ALTURA = 1250, 500
FPS = 60

# Espaço do céu no topo e limites do asfalto
CEU_ALTURA = 115
CHAO_TOPO = 378
CHAO_BASE = 472

# Tamanho padrão (maior lado) para TODOS os personagens ficarem proporcionais
ALTURA_PERSONAGEM = 90

# Caminho seguro para salvar o histórico dentro da pasta "recordes"
PASTA_ATUAL = os.path.dirname(os.path.abspath(__file__))
PASTA_RECORDES = os.path.join(PASTA_ATUAL, "recordes")
os.makedirs(PASTA_RECORDES, exist_ok=True)
ARQUIVO_RECORDES = os.path.join(PASTA_RECORDES, "historico.json")

# Cores
COR_CEU = (74, 246, 252)
COR_SOMBRA = (35, 35, 40)
COR_JOGADOR = (50, 150, 255)
COR_ATAQUE = (255, 220, 50)
COR_INIMIGO = (220, 60, 60)
COR_ITEM_CURA = (60, 220, 100)
COR_ITEM_BUFF = (255, 165, 0)
BRANCO = (255, 255, 255)
PRETO = (0, 0, 0)


def encontrar_arquivo(caminhos_possiveis):
    """Procura o arquivo tanto na raiz quanto dentro de assets/."""
    for caminho in caminhos_possiveis:
        if os.path.exists(caminho):
            return caminho
    return None


def carregar_recordes():
    if not os.path.exists(ARQUIVO_RECORDES):
        with open(ARQUIVO_RECORDES, "w", encoding="utf-8") as f:
            json.dump([], f)
        return []
    try:
        with open(ARQUIVO_RECORDES, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return []


def salvar_recorde(nova_pontuacao):
    recordes = carregar_recordes()
    if nova_pontuacao > 0:
        recordes.append(nova_pontuacao)
    recordes = sorted(recordes, reverse=True)[:5]
    with open(ARQUIVO_RECORDES, "w", encoding="utf-8") as f:
        json.dump(recordes, f)
    return recordes


def aplicar_volume_geral(volume_geral, sons):
    """Atualiza em tempo real o volume da música de fundo e de todos os efeitos."""
    volume_geral = max(0.0, min(1.0, volume_geral))
    try:
        if pygame.mixer.get_init():
            pygame.mixer.music.set_volume(volume_geral * 0.45)
            proporcoes = {"botao": 0.85, "drop": 0.95, "soco": 0.90}
            for chave, som in sons.items():
                if som:
                    som.set_volume(volume_geral * proporcoes.get(chave, 0.85))
    except Exception:
        pass
    return volume_geral

def caminho_recurso(caminho_relativo):
    """Retorna o caminho correto tanto rodando via Python quanto empacotado no .exe."""
    base = getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__)))
    return os.path.join(base, caminho_relativo)


def carregar_audio(volume_inicial=0.7):
    """Carrega a música de fundo e os efeitos sonoros."""
    sons = {"botao": None, "drop": None, "soco": None}
    try:
        if not pygame.mixer.get_init():
            pygame.mixer.init()

        base_sounds = os.path.join("assets", "sounds") if os.path.exists(os.path.join("assets", "sounds")) else "sounds"

        caminho_musica = os.path.join(base_sounds, "sound_background", "musica_fundo.mp3")
        if os.path.exists(caminho_musica):
            pygame.mixer.music.load(caminho_musica)
            pygame.mixer.music.play(-1)

        pasta_efeitos = os.path.join(base_sounds, "sounds effect")
        mapa_efeitos = {
            "botao": "efeito_sonoro_botao_clicado.mp3",
            "drop": "efeito_sonoro_drop_equipado.mp3",
            "soco": "efeito_sonoro_soco.mp3",
        }

        for chave, nome_arquivo in mapa_efeitos.items():
            caminho_sfx = os.path.join(pasta_efeitos, nome_arquivo)
            if os.path.exists(caminho_sfx):
                sons[chave] = pygame.mixer.Sound(caminho_sfx)

        aplicar_volume_geral(volume_inicial, sons)
    except Exception as e:
        print(f"Aviso ao carregar áudio: {e}")

    return sons


def carregar_icones():
    """Carrega os ícones de configuração e áudio da pasta icones/."""
    caminho_cfg = encontrar_arquivo([
        os.path.join("icones", "icone_config.png"),
        os.path.join("assets", "icones", "icone_config.png"),
    ])
    ico_config_inicio = None
    ico_config_hud = None
    if caminho_cfg:
        raw_cfg = pygame.image.load(caminho_cfg).convert_alpha()
        ico_config_inicio = pygame.transform.scale(raw_cfg, (50, 50))
        ico_config_hud = pygame.transform.scale(raw_cfg, (34, 34))

    caminho_aud = encontrar_arquivo([
        os.path.join("icones", "icone_audio.png"),
        os.path.join("assets", "icones", "icone_audio.png"),
    ])
    ico_audio = None
    if caminho_aud:
        raw_aud = pygame.image.load(caminho_aud).convert_alpha()
        ico_audio = pygame.transform.scale(raw_aud, (44, 44))

    return {
        "config_inicio": ico_config_inicio,
        "config_hud": ico_config_hud,
        "audio": ico_audio,
    }


def desenhar_texto_estilizado(
    tela,
    fonte,
    texto,
    cor_texto,
    x,
    y,
    cor_borda=PRETO,
    espessura_borda=2,
    sombra_offset=4,
    centralizar=False,
):
    surf_texto = fonte.render(texto, False, cor_texto)
    if centralizar:
        x = x - surf_texto.get_width() // 2

    if sombra_offset > 0:
        surf_sombra = fonte.render(texto, False, (0, 0, 0))
        surf_sombra.set_alpha(150)
        tela.blit(surf_sombra, (x + sombra_offset, y + sombra_offset))

    if espessura_borda > 0:
        surf_borda = fonte.render(texto, False, cor_borda)
        for dx in range(-espessura_borda, espessura_borda + 1):
            for dy in range(-espessura_borda, espessura_borda + 1):
                if dx != 0 or dy != 0:
                    tela.blit(surf_borda, (x + dx, y + dy))

    tela.blit(surf_texto, (x, y))
    return surf_texto.get_rect(topleft=(x, y))


def desenhar_botao_pixel(tela, rect, texto, fonte, mouse_pos, cor_base=(255, 205, 30), cor_hover=(255, 232, 85)):
    """Desenha um botão estilo arcade pixel art com borda dupla e sombra."""
    hover = rect.collidepoint(mouse_pos)
    cor_atual = cor_hover if hover else cor_base
    deslocamento_y = -2 if hover else 0
    r = rect.move(0, deslocamento_y)

    pygame.draw.rect(tela, (15, 15, 20), r.move(4, 5))
    pygame.draw.rect(tela, PRETO, r.inflate(6, 6))
    pygame.draw.rect(tela, cor_atual, r)
    pygame.draw.line(tela, (255, 250, 175), (r.left + 2, r.top + 2), (r.right - 3, r.top + 2), 3)
    pygame.draw.line(tela, (205, 140, 10), (r.left + 2, r.bottom - 3), (r.right - 3, r.bottom - 3), 3)

    surf_txt = fonte.render(texto, False, PRETO)
    txt_x = r.centerx - surf_txt.get_width() // 2
    txt_y = r.centery - surf_txt.get_height() // 2 + 1
    tela.blit(surf_txt, (txt_x, txt_y))
    return hover


def abrir_modal_config(tela, relogio, fundo_congelado, fonte, fonte_media, icones, sons, volume_atual, titulo="CONFIGURACOES"):
    """Abre a janela de volume pausando o fundo atual (serve na tela inicial e durante o jogo)."""
    painel_cfg = pygame.Rect(LARGURA // 2 - 230, ALTURA // 2 - 125, 460, 250)
    slider_rect = pygame.Rect(painel_cfg.x + 135, painel_cfg.y + 115, 230, 16)
    ico_audio_rect = pygame.Rect(painel_cfg.x + 65, painel_cfg.y + 100, 44, 44)
    btn_fechar_cfg = pygame.Rect(painel_cfg.centerx - 95, painel_cfg.bottom - 62, 190, 40)

    arrastando_slider = False
    volume_antes_mute = volume_atual if volume_atual > 0 else 0.7

    while True:
        relogio.tick(FPS)
        mouse_pos = pygame.mouse.get_pos()

        for evento in pygame.event.get():
            if evento.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

            if evento.type == pygame.KEYDOWN:
                if evento.key in (pygame.K_ESCAPE, pygame.K_RETURN):
                    if sons["botao"]:
                        sons["botao"].play()
                    return volume_atual

            if evento.type == pygame.MOUSEBUTTONDOWN and evento.button == 1:
                if slider_rect.inflate(16, 24).collidepoint(mouse_pos):
                    arrastando_slider = True
                    novo_vol = (mouse_pos[0] - slider_rect.left) / slider_rect.width
                    volume_atual = aplicar_volume_geral(novo_vol, sons)
                    if volume_atual > 0:
                        volume_antes_mute = volume_atual
                elif ico_audio_rect.collidepoint(mouse_pos):
                    if volume_atual > 0:
                        volume_antes_mute = volume_atual
                        volume_atual = aplicar_volume_geral(0.0, sons)
                    else:
                        volume_atual = aplicar_volume_geral(volume_antes_mute, sons)
                        if sons["botao"]:
                            sons["botao"].play()
                elif btn_fechar_cfg.collidepoint(mouse_pos) or not painel_cfg.collidepoint(mouse_pos):
                    if sons["botao"]:
                        sons["botao"].play()
                    return volume_atual

            if evento.type == pygame.MOUSEBUTTONUP and evento.button == 1:
                arrastando_slider = False

            if evento.type == pygame.MOUSEMOTION and arrastando_slider:
                novo_vol = (mouse_pos[0] - slider_rect.left) / slider_rect.width
                volume_atual = aplicar_volume_geral(novo_vol, sons)
                if volume_atual > 0:
                    volume_antes_mute = volume_atual

        # Redesenha o frame exato onde o jogo/menu estava + camada escura
        tela.blit(fundo_congelado, (0, 0))
        overlay = pygame.Surface((LARGURA, ALTURA), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 165))
        tela.blit(overlay, (0, 0))

        # Moldura pixel art da janela
        pygame.draw.rect(tela, (15, 15, 20), painel_cfg.move(5, 5))
        pygame.draw.rect(tela, PRETO, painel_cfg.inflate(6, 6))
        pygame.draw.rect(tela, (32, 36, 48), painel_cfg)
        pygame.draw.rect(tela, (255, 210, 50), painel_cfg, width=3)

        desenhar_texto_estilizado(
            tela,
            fonte_media,
            titulo,
            (255, 220, 60),
            painel_cfg.centerx,
            painel_cfg.y + 24,
            espessura_borda=2,
            sombra_offset=3,
            centralizar=True,
        )

        # Ícone de áudio com opacidade baixa quando o volume está no 0
        if icones["audio"]:
            img_aud = icones["audio"].copy()
            img_aud.set_alpha(95 if volume_atual <= 0.001 else 255)
            tela.blit(img_aud, ico_audio_rect.topleft)

        # Barra do controle de volume
        pygame.draw.rect(tela, PRETO, slider_rect.inflate(4, 4))
        pygame.draw.rect(tela, (65, 70, 88), slider_rect)

        larg_preenchida = int(slider_rect.width * volume_atual)
        if larg_preenchida > 0:
            cor_barra = (255, 205, 30) if volume_atual > 0 else (120, 120, 120)
            pygame.draw.rect(tela, cor_barra, (slider_rect.left, slider_rect.top, larg_preenchida, slider_rect.height))

        # Pino do slider
        pino_x = slider_rect.left + larg_preenchida
        pino_rect = pygame.Rect(pino_x - 8, slider_rect.centery - 13, 16, 26)
        pygame.draw.rect(tela, PRETO, pino_rect.inflate(4, 4))
        pygame.draw.rect(tela, BRANCO, pino_rect)

        # Porcentagem
        pct_texto = f"{int(round(volume_atual * 100))}%"
        desenhar_texto_estilizado(
            tela,
            fonte,
            pct_texto,
            BRANCO if volume_atual > 0 else (150, 150, 150),
            slider_rect.right + 16,
            slider_rect.centery - 8,
            espessura_borda=2,
            sombra_offset=2,
        )

        desenhar_botao_pixel(tela, btn_fechar_cfg, "CONTINUAR", fonte, mouse_pos)
        pygame.display.flip()


def redimensionar_proporcional(img, tamanho_max=ALTURA_PERSONAGEM):
    rect_util = img.get_bounding_rect()
    if rect_util.width > 0 and rect_util.height > 0:
        img = img.subsurface(rect_util)
    maior_lado = max(1, img.get_width(), img.get_height())
    proporcao = tamanho_max / maior_lado
    nova_larg = max(16, int(img.get_width() * proporcao))
    nova_alt = max(16, int(img.get_height() * proporcao))
    return pygame.transform.scale(img, (nova_larg, nova_alt))


def carregar_sprites_jogador():
    base = os.path.join("assets", "personagem")
    animacoes = {
        "caminhada": {"esquerda": [], "direita": []},
        "hit": {"esquerda": [], "direita": []},
        "pose": {"esquerda": [], "direita": []},
    }

    pastas = {
        "caminhada": os.path.join(base, "caminhada"),
        "hit": os.path.join(base, "hit"),
        "pose": os.path.join(base, "pose_luta"),
    }

    for acao, caminho_pasta in pastas.items():
        if not os.path.exists(caminho_pasta):
            continue

        arquivos = [f for f in os.listdir(caminho_pasta) if f.lower().endswith(".png")]
        arquivos.sort(
            key=lambda nome: int(nome.split("-")[0].strip())
            if "-" in nome and nome.split("-")[0].strip().isdigit()
            else 999
        )

        for nome_arq in arquivos:
            caminho_completo = os.path.join(caminho_pasta, nome_arq)
            img = pygame.image.load(caminho_completo).convert_alpha()
            img_escalada = redimensionar_proporcional(img, ALTURA_PERSONAGEM)

            num_frame = int(nome_arq.split("-")[0].strip()) if "-" in nome_arq and nome_arq.split("-")[0].strip().isdigit() else 0

            if 1 <= num_frame <= 4:
                animacoes[acao]["direita"].append(img_escalada)
            elif 5 <= num_frame <= 8:
                animacoes[acao]["esquerda"].append(img_escalada)

    return animacoes


def carregar_sprites_inimigo(numero_inimigo):
    base = os.path.join("assets", "inimigos")
    animacoes = {
        "caminhada": {"esquerda": [], "direita": []},
        "hit": {"esquerda": [], "direita": []},
        "pose": {"esquerda": [], "direita": []},
    }

    pastas = {
        "caminhada": os.path.join(base, "caminhadas_inimigos", f"caminhada_inimigo{numero_inimigo}"),
        "hit": os.path.join(base, "hits_inimigos", f"hits_inimigo{numero_inimigo}"),
        "pose": os.path.join(base, "poses_luta", f"pose_inimigo{numero_inimigo}"),
    }

    for acao, caminho_pasta in pastas.items():
        if not os.path.exists(caminho_pasta):
            continue

        arquivos = [f for f in os.listdir(caminho_pasta) if f.lower().endswith(".png")]
        arquivos.sort(
            key=lambda nome: int(nome.split("-")[0].strip())
            if "-" in nome and nome.split("-")[0].strip().isdigit()
            else 999
        )

        for nome_arq in arquivos:
            caminho_completo = os.path.join(caminho_pasta, nome_arq)
            img = pygame.image.load(caminho_completo).convert_alpha()
            img_escalada = redimensionar_proporcional(img, ALTURA_PERSONAGEM)

            nome_lower = nome_arq.lower()
            if "esquerd" in nome_lower:
                animacoes[acao]["direita"].append(img_escalada)
            elif "direit" in nome_lower:
                animacoes[acao]["esquerda"].append(img_escalada)

    return animacoes


class Nuvem:
    def __init__(self, imagem, largura_tela, x_inicial=None):
        escala_var = random.uniform(0.75, 1.15)
        larg = max(35, int(imagem.get_width() * escala_var))
        alt = max(18, int(imagem.get_height() * escala_var))
        self.imagem = pygame.transform.scale(imagem, (larg, alt))

        self.largura_tela = largura_tela
        self.x = x_inicial if x_inicial is not None else random.randint(0, largura_tela)
        self.y = random.randint(8, 95)
        self.velocidade = random.uniform(0.25, 0.6)

    def atualizar(self):
        self.x -= self.velocidade
        if self.x < -self.imagem.get_width():
            self.x = self.largura_tela + random.randint(5, 50)
            self.y = random.randint(8, 95)

    def desenhar(self, tela, camera_x=0):
        pos_x = int((self.x - camera_x * 0.25) % (self.largura_tela + 150)) - 75
        tela.blit(self.imagem, (pos_x, self.y))


class Entidade:
    def __init__(self, x, y, largura, altura):
        self.x = x
        self.y = y
        self.largura = largura
        self.altura = altura

    def get_rect_corpo(self):
        return pygame.Rect(self.x - self.largura // 2, self.y - self.altura, self.largura, self.altura)

    def desenhar_sombra(self, tela, camera_x=0):
        screen_x = self.x - camera_x
        sombra_rect = pygame.Rect(screen_x - self.largura // 2, self.y - 6, self.largura, 12)
        pygame.draw.ellipse(tela, COR_SOMBRA, sombra_rect)


class Jogador(Entidade):
    def __init__(self, x, y, sprites):
        super().__init__(x, y, 36, ALTURA_PERSONAGEM)
        self.sprites = sprites
        self.velocidade_base = 5.5
        self.direcao = 1
        self.vida_max = 100
        self.vida = 100
        self.pontos = 0

        self.atacando = False
        self.timer_ataque = 0
        self.cooldown_ataque = 0
        self.timer_levou_hit = 0
        self.dano_base = 25
        self.buff_picanha = False
        self.timer_buff = 0

        self.estado = "parado"
        self.frame_atual = 0.0
        self.vel_animacao = 0.18

    def atualizar(self, teclas):
        vel_atual = self.velocidade_base * (1.3 if self.buff_picanha else 1.0)
        dx, dy = 0, 0

        if teclas[pygame.K_LEFT] or teclas[pygame.K_a]:
            dx = -vel_atual
            self.direcao = -1
        if teclas[pygame.K_RIGHT] or teclas[pygame.K_d]:
            dx = vel_atual
            self.direcao = 1
        if teclas[pygame.K_UP] or teclas[pygame.K_w]:
            dy = -vel_atual * 0.9
        if teclas[pygame.K_DOWN] or teclas[pygame.K_s]:
            dy = vel_atual * 0.9

        self.x += dx
        self.y = max(CHAO_TOPO, min(CHAO_BASE, self.y + dy))

        if self.timer_ataque > 0:
            self.timer_ataque -= 1
        else:
            self.atacando = False

        if self.timer_levou_hit > 0:
            self.timer_levou_hit -= 1

        if self.cooldown_ataque > 0:
            self.cooldown_ataque -= 1

        if self.buff_picanha:
            self.timer_buff -= 1
            if self.timer_buff <= 0:
                self.buff_picanha = False

        if self.timer_levou_hit > 0:
            self.estado = "hit"
        elif self.atacando:
            self.estado = "ataque"
        elif dx != 0 or dy != 0:
            self.estado = "caminhada"
        else:
            self.estado = "parado"

        dir_str = "direita" if self.direcao == 1 else "esquerda"

        if self.estado == "parado":
            self.frame_atual = 0.0
        elif self.estado == "ataque":
            lista = self.sprites.get("pose", {}).get(dir_str, [])
            if lista:
                progresso = 1.0 - (self.timer_ataque / 14.0)
                self.frame_atual = min(len(lista) - 1, max(0, int(progresso * len(lista))))
        elif self.estado == "hit":
            lista = self.sprites.get("hit", {}).get(dir_str, [])
            if lista:
                self.frame_atual = min(len(lista) - 1, self.frame_atual + 0.25)
        else:
            lista = self.sprites.get("caminhada", {}).get(dir_str, [])
            if lista:
                self.frame_atual = (self.frame_atual + self.vel_animacao) % len(lista)

    def atacar(self):
        if self.cooldown_ataque == 0:
            self.atacando = True
            self.timer_ataque = 14
            self.cooldown_ataque = 20
            self.frame_atual = 0.0
            return True
        return False

    def get_hitbox_ataque(self):
        alcance = 68 if self.buff_picanha else 48
        if self.direcao == 1:
            return pygame.Rect(self.x, self.y - 65, alcance, 45)
        else:
            return pygame.Rect(self.x - alcance, self.y - 65, alcance, 45)

    def desenhar(self, tela, camera_x=0):
        self.desenhar_sombra(tela, camera_x)
        screen_x = self.x - camera_x
        dir_str = "direita" if self.direcao == 1 else "esquerda"

        chave_pasta = "caminhada" if self.estado == "parado" else ("pose" if self.estado == "ataque" else self.estado)
        lista_frames = self.sprites.get(chave_pasta, {}).get(dir_str, [])

        if lista_frames:
            idx = 0 if self.estado == "parado" else (int(self.frame_atual) % len(lista_frames))
            img = lista_frames[idx]
            pos_x = int(screen_x - img.get_width() // 2)
            pos_y = int(self.y - img.get_height())

            if self.buff_picanha:
                aura_rect = pygame.Rect(screen_x - 20, self.y - 7, 40, 14)
                pygame.draw.ellipse(tela, COR_ITEM_BUFF, aura_rect, width=2)

            tela.blit(img, (pos_x, pos_y))
        else:
            rect_tela = pygame.Rect(screen_x - self.largura // 2, self.y - self.altura, self.largura, self.altura)
            pygame.draw.rect(tela, COR_JOGADOR, rect_tela, border_radius=5)


class Inimigo(Entidade):
    def __init__(self, sprites, camera_x, tipo=1):
        lado = random.choice(["esquerda", "direita", "cima", "baixo"])
        if lado == "esquerda":
            x, y = camera_x - 35, random.randint(CHAO_TOPO, CHAO_BASE)
        elif lado == "direita":
            x, y = camera_x + LARGURA + 35, random.randint(CHAO_TOPO, CHAO_BASE)
        elif lado == "cima":
            x, y = camera_x + random.randint(40, LARGURA - 40), CHAO_TOPO - 5
        else:
            x, y = camera_x + random.randint(40, LARGURA - 40), CHAO_BASE + 25

        super().__init__(x, y, 36, ALTURA_PERSONAGEM)
        self.sprites = sprites
        self.tipo = tipo
        self.cooldown_dano = 0

        if tipo == 1:
            self.velocidade = random.uniform(1.3, 2.0)
            self.vida_max = 50
            self.dano = 10
            self.pontos_valor = 100
        elif tipo == 2:
            self.velocidade = random.uniform(2.2, 3.0)
            self.vida_max = 40
            self.dano = 8
            self.pontos_valor = 150
        else:
            self.velocidade = random.uniform(0.9, 1.4)
            self.vida_max = 100
            self.dano = 18
            self.pontos_valor = 250

        self.vida = self.vida_max

        self.direcao = "direita"
        self.estado = "caminhada"
        self.frame_atual = 0.0
        self.vel_animacao = 0.16
        self.timer_hit_anim = 0

    def atualizar(self, jogador):
        dx = jogador.x - self.x
        dy = jogador.y - self.y
        distancia = max(1.0, (dx**2 + dy**2) ** 0.5)

        if self.cooldown_dano > 0:
            self.cooldown_dano -= 1

        if self.timer_hit_anim > 0:
            self.timer_hit_anim -= 1
            self.estado = "hit"
            empurrao = -1.2 if self.direcao == "direita" else 1.2
            self.x += empurrao
        else:
            if dx < -2:
                self.direcao = "esquerda"
            elif dx > 2:
                self.direcao = "direita"

            if distancia > 38:
                self.x += (dx / distancia) * self.velocidade
                self.y += (dy / distancia) * self.velocidade
                self.estado = "caminhada"
            else:
                self.estado = "pose"

        self.y = max(CHAO_TOPO, min(CHAO_BASE, self.y))

        lista_frames = self.sprites.get(self.estado, {}).get(self.direcao, [])
        if lista_frames:
            if self.estado == "hit":
                self.frame_atual = min(len(lista_frames) - 1, self.frame_atual + 0.25)
            else:
                self.frame_atual = (self.frame_atual + self.vel_animacao) % len(lista_frames)

    def desenhar(self, tela, camera_x=0):
        self.desenhar_sombra(tela, camera_x)
        screen_x = self.x - camera_x
        lista_frames = self.sprites.get(self.estado, {}).get(self.direcao, [])

        if not lista_frames:
            lista_frames = self.sprites.get("caminhada", {}).get(self.direcao, [])

        if lista_frames:
            img = lista_frames[int(self.frame_atual) % len(lista_frames)]
            pos_x = int(screen_x - img.get_width() // 2)
            pos_y = int(self.y - img.get_height())
            tela.blit(img, (pos_x, pos_y))
        else:
            rect_tela = pygame.Rect(screen_x - self.largura // 2, self.y - self.altura, self.largura, self.altura)
            pygame.draw.rect(tela, COR_INIMIGO, rect_tela, border_radius=5)

        largura_barra = max(0, int(30 * (self.vida / self.vida_max)))
        pygame.draw.rect(tela, PRETO, (screen_x - 16, self.y - ALTURA_PERSONAGEM - 10, 32, 5))
        pygame.draw.rect(tela, COR_ITEM_CURA, (screen_x - 15, self.y - ALTURA_PERSONAGEM - 9, largura_barra, 3))


class ItemCeu(Entidade):
    def __init__(self, imgs_drops, camera_x):
        x = camera_x + random.randint(60, LARGURA - 60)
        y_chao = random.randint(CHAO_TOPO + 8, CHAO_BASE - 8)
        super().__init__(x, y_chao, 28, 28)
        self.altura_z = float(random.randint(300, 420))
        self.vel_queda = 3.2
        self.tipo = random.choice(["cervejinha", "picanha"])
        self.imagem = imgs_drops.get(self.tipo)
        self.tempo_vida_chao = 480

    def atualizar(self):
        if self.altura_z > 0.0:
            self.altura_z = max(0.0, self.altura_z - self.vel_queda)
        else:
            self.tempo_vida_chao -= 1

    def desenhar(self, tela, camera_x=0):
        screen_x = self.x - camera_x
        escala = max(0.3, 1 - (self.altura_z / 420))
        larg_sombra = int(self.largura * escala)
        pygame.draw.ellipse(tela, COR_SOMBRA, (screen_x - larg_sombra // 2, self.y - 5, larg_sombra, 10))

        pos_visual_y = int(self.y - self.altura_z - self.altura)
        pos_visual_x = int(screen_x - self.largura // 2)

        if self.imagem:
            if self.tempo_vida_chao > 120 or (self.tempo_vida_chao // 8) % 2 == 0:
                tela.blit(self.imagem, (pos_visual_x, pos_visual_y))
        else:
            cor = COR_ITEM_CURA if self.tipo == "cervejinha" else COR_ITEM_BUFF
            pygame.draw.rect(tela, cor, (pos_visual_x, pos_visual_y, self.largura, self.altura), border_radius=4)


def tela_inicio(tela, relogio, fonte, fonte_media, icones, sons, volume_atual):
    """Tela inicial com botão JOGAR pixelado amarelo e configurações."""
    caminho_bg = encontrar_arquivo([
        os.path.join("tela_inicio", "tela_inicio.jpg"),
        os.path.join("tela_inicio", "tela_inicio.png"),
        os.path.join("assets", "tela_inicio", "tela_inicio.jpg"),
        os.path.join("assets", "tela_inicio", "tela_inicio.png"),
    ])
    img_fundo = None
    if caminho_bg:
        raw_bg = pygame.image.load(caminho_bg).convert()
        img_fundo = pygame.transform.scale(raw_bg, (LARGURA, ALTURA))

    btn_jogar = pygame.Rect(LARGURA // 2 - 125, 295, 250, 56)
    btn_config = pygame.Rect(LARGURA - 115, 26, 56, 56)

    while True:
        relogio.tick(FPS)
        mouse_pos = pygame.mouse.get_pos()

        for evento in pygame.event.get():
            if evento.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

            if evento.type == pygame.KEYDOWN:
                if evento.key in (pygame.K_RETURN, pygame.K_SPACE):
                    if sons["botao"]:
                        sons["botao"].play()
                    return volume_atual

            if evento.type == pygame.MOUSEBUTTONDOWN and evento.button == 1:
                if btn_jogar.collidepoint(mouse_pos):
                    if sons["botao"]:
                        sons["botao"].play()
                    return volume_atual
                elif btn_config.collidepoint(mouse_pos):
                    if sons["botao"]:
                        sons["botao"].play()
                    fundo_snapshot = tela.copy()
                    volume_atual = abrir_modal_config(
                        tela, relogio, fundo_snapshot, fonte, fonte_media, icones, sons, volume_atual
                    )

        if img_fundo:
            tela.blit(img_fundo, (0, 0))
        else:
            tela.fill(COR_CEU)

        if icones["config_inicio"]:
            pos_cfg = btn_config.move(0, -2 if btn_config.collidepoint(mouse_pos) else 0)
            tela.blit(icones["config_inicio"], pos_cfg.topleft)

        desenhar_botao_pixel(tela, btn_jogar, "JOGAR", fonte_media, mouse_pos)
        pygame.display.flip()


def iniciar_partida(tela, relogio, fonte, fonte_media, fonte_grande, icones, sons, volume_atual):
    """Loop principal da partida com botão de configurações/pausa no canto superior direito."""
    cenario_raw = pygame.image.load("assets/cenario/cenario(atualizado).png").convert_alpha()
    rect_util = cenario_raw.get_bounding_rect()
    cenario_recortado = cenario_raw.subsurface(rect_util)
    cenario_img = pygame.transform.scale(cenario_recortado, (LARGURA, ALTURA - CEU_ALTURA))

    fator_escala = LARGURA / 10000
    imgs_nuvens = []
    for i in range(1, 11):
        caminho_nuvem = f"assets/nuvens/n{i}.png"
        if os.path.exists(caminho_nuvem):
            img = pygame.image.load(caminho_nuvem).convert_alpha()
            if img.get_width() > 250:
                nova_larg = max(40, int(img.get_width() * fator_escala))
                nova_alt = max(20, int(img.get_height() * fator_escala))
                img = pygame.transform.scale(img, (nova_larg, nova_alt))
            imgs_nuvens.append(img)

    nuvens = []
    if imgs_nuvens:
        for idx in range(18):
            x_espacado = int((LARGURA / 18) * idx) + random.randint(-15, 15)
            nuvens.append(Nuvem(random.choice(imgs_nuvens), LARGURA, x_inicial=x_espacado))

    imgs_drops = {}
    for nome_drop in ["cervejinha", "picanha"]:
        caminho_drop = f"assets/drops/{nome_drop}.png"
        if os.path.exists(caminho_drop):
            img = pygame.image.load(caminho_drop).convert_alpha()
            imgs_drops[nome_drop] = pygame.transform.scale(img, (28, 28))

    sprites_jogador = carregar_sprites_jogador()

    banco_inimigos = {}
    for num in [1, 2, 3, 4, 5]:
        dados_inimigo = carregar_sprites_inimigo(num)
        if dados_inimigo["caminhada"]["esquerda"] or dados_inimigo["caminhada"]["direita"]:
            banco_inimigos[num] = dados_inimigo

    jogador = Jogador(LARGURA // 2, (CHAO_TOPO + CHAO_BASE) // 2, sprites_jogador)
    inimigos = []
    itens = []

    timer_spawn_inimigo = 0
    timer_spawn_item = 150
    game_over = False
    recordes = carregar_recordes()
    recorde_salvo = False

    # Botão de Configurações / Pausa no canto superior direito da partida
    btn_config_hud = pygame.Rect(LARGURA - 56, 10, 42, 42)

    while True:
        relogio.tick(FPS)
        mouse_pos = pygame.mouse.get_pos()
        camera_x = jogador.x - LARGURA // 2

        for evento in pygame.event.get():
            if evento.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

            # Clicar no ícone de configuração (ou apertar ESC) pausa o jogo e abre o volume
            if evento.type == pygame.MOUSEBUTTONDOWN and evento.button == 1:
                if btn_config_hud.collidepoint(mouse_pos):
                    if sons["botao"]:
                        sons["botao"].play()
                    fundo_congelado = tela.copy()
                    volume_atual = abrir_modal_config(
                        tela,
                        relogio,
                        fundo_congelado,
                        fonte,
                        fonte_media,
                        icones,
                        sons,
                        volume_atual,
                        titulo="PAUSA / AUDIO",
                    )

            if evento.type == pygame.KEYDOWN:
                if evento.key == pygame.K_ESCAPE:
                    if sons["botao"]:
                        sons["botao"].play()
                    fundo_congelado = tela.copy()
                    volume_atual = abrir_modal_config(
                        tela,
                        relogio,
                        fundo_congelado,
                        fonte,
                        fonte_media,
                        icones,
                        sons,
                        volume_atual,
                        titulo="PAUSA / AUDIO",
                    )

                if not game_over and evento.key in (pygame.K_SPACE, pygame.K_j, pygame.K_z):
                    if jogador.atacar():
                        if sons["soco"]:
                            sons["soco"].play()

                        hitbox = jogador.get_hitbox_ataque()
                        dano = jogador.dano_base * (2 if jogador.buff_picanha else 1)
                        for inimigo in inimigos[:]:
                            mesma_profundidade = abs(jogador.y - inimigo.y) < 28
                            if mesma_profundidade and hitbox.colliderect(inimigo.get_rect_corpo()):
                                if inimigo.vida > 0:
                                    inimigo.vida -= dano
                                    inimigo.x += 22 * jogador.direcao
                                    inimigo.frame_atual = 0.0
                                    inimigo.timer_hit_anim = 20
                                    if inimigo.vida <= 0:
                                        inimigo.vida = 0
                                        jogador.pontos += inimigo.pontos_valor

                if not game_over and evento.key == pygame.K_t:
                    itens.append(ItemCeu(imgs_drops, camera_x))

                if game_over and evento.key == pygame.K_r:
                    if sons["botao"]:
                        sons["botao"].play()
                        pygame.time.delay(140)
                    return volume_atual

        if not game_over:
            for nuvem in nuvens:
                nuvem.atualizar()

            teclas = pygame.key.get_pressed()
            jogador.atualizar(teclas)
            camera_x = jogador.x - LARGURA // 2

            timer_spawn_inimigo -= 1
            if timer_spawn_inimigo <= 0:
                if banco_inimigos:
                    tipo_sorteado = random.choice(list(banco_inimigos.keys()))
                    inimigos.append(Inimigo(banco_inimigos[tipo_sorteado], camera_x, tipo=tipo_sorteado))
                else:
                    inimigos.append(Inimigo({}, camera_x, tipo=1))
                timer_spawn_inimigo = max(45, 130 - (jogador.pontos // 300) * 10)

            timer_spawn_item -= 1
            if timer_spawn_item <= 0:
                itens.append(ItemCeu(imgs_drops, camera_x))
                timer_spawn_item = random.randint(240, 420)

            for inimigo in inimigos[:]:
                inimigo.atualizar(jogador)

                if inimigo.vida <= 0 and inimigo.timer_hit_anim <= 0:
                    inimigos.remove(inimigo)
                    continue

                if inimigo.vida > 0:
                    mesma_profundidade = abs(jogador.y - inimigo.y) < 22
                    if mesma_profundidade and jogador.get_rect_corpo().colliderect(inimigo.get_rect_corpo()):
                        if inimigo.cooldown_dano == 0:
                            jogador.vida -= inimigo.dano
                            jogador.timer_levou_hit = 14
                            jogador.frame_atual = 0.0
                            inimigo.cooldown_dano = 45
                            if jogador.vida <= 0:
                                jogador.vida = 0
                                game_over = True
                                if not recorde_salvo:
                                    recordes = salvar_recorde(jogador.pontos)
                                    recorde_salvo = True

            for item in itens[:]:
                item.atualizar()
                if item.tempo_vida_chao <= 0:
                    itens.remove(item)
                    continue

                if item.altura_z == 0.0 and abs(jogador.y - item.y) < 25:
                    if jogador.get_rect_corpo().colliderect(item.get_rect_corpo()):
                        if sons["drop"]:
                            sons["drop"].play()

                        if item.tipo == "cervejinha":
                            jogador.vida = min(jogador.vida_max, jogador.vida + 30)
                        elif item.tipo == "picanha":
                            jogador.vida = jogador.vida_max
                            jogador.buff_picanha = True
                            jogador.timer_buff = 600
                        itens.remove(item)

        # --- RENDERIZAÇÃO COM CENÁRIO INFINITO ---
        tela.fill(COR_CEU)
        for nuvem in nuvens:
            nuvem.desenhar(tela, camera_x)

        offset_cenario = -(int(camera_x) % LARGURA)
        tela.blit(cenario_img, (offset_cenario - LARGURA, CEU_ALTURA))
        tela.blit(cenario_img, (offset_cenario, CEU_ALTURA))
        tela.blit(cenario_img, (offset_cenario + LARGURA, CEU_ALTURA))

        todas_entidades = [jogador] + inimigos + itens
        todas_entidades.sort(key=lambda e: e.y)

        for entidade in todas_entidades:
            entidade.desenhar(tela, camera_x)

        # --- HUD FIXO NA TELA ---
        pygame.draw.rect(tela, (20, 20, 25), (18, 12, 208, 26), border_radius=4)
        pygame.draw.rect(tela, BRANCO, (18, 12, 208, 26), width=2, border_radius=4)
        pygame.draw.rect(tela, COR_ITEM_CURA, (22, 16, int(200 * (jogador.vida / jogador.vida_max)), 18), border_radius=2)

        melhor_atual = max([jogador.pontos] + recordes) if recordes else jogador.pontos
        desenhar_texto_estilizado(
            tela,
            fonte,
            f"PONTOS: {jogador.pontos}  |  RECORDE: {melhor_atual}",
            (255, 230, 80),
            240,
            15,
            espessura_borda=2,
            sombra_offset=3,
        )

        # Botão de Configurações no canto superior direito durante a partida
        hover_cfg = btn_config_hud.collidepoint(mouse_pos)
        r_cfg = btn_config_hud.move(0, -1 if hover_cfg else 0)
        pygame.draw.rect(tela, (15, 15, 20), r_cfg.move(2, 3), border_radius=6)
        pygame.draw.rect(tela, (32, 36, 48) if not hover_cfg else (52, 58, 76), r_cfg, border_radius=6)
        pygame.draw.rect(tela, (255, 210, 50) if hover_cfg else BRANCO, r_cfg, width=2, border_radius=6)
        if icones["config_hud"]:
            tela.blit(icones["config_hud"], (r_cfg.centerx - 17, r_cfg.centery - 17))

        if jogador.buff_picanha:
            desenhar_texto_estilizado(
                tela,
                fonte,
                "MODO PICANHA ATIVO (2X DANO + VELOCIDADE)!",
                (255, 165, 0),
                20,
                46,
                espessura_borda=2,
                sombra_offset=3,
            )

        # --- TELA DE GAME OVER ARCADE ---
        if game_over:
            overlay = pygame.Surface((LARGURA, ALTURA), pygame.SRCALPHA)
            overlay.fill((0, 0, 0, 190))
            tela.blit(overlay, (0, 0))

            painel_larg, painel_alt = 540, 360
            painel_x = LARGURA // 2 - painel_larg // 2
            painel_y = ALTURA // 2 - painel_alt // 2
            pygame.draw.rect(tela, (25, 25, 32), (painel_x, painel_y, painel_larg, painel_alt), border_radius=12)
            pygame.draw.rect(tela, (255, 210, 50), (painel_x, painel_y, painel_larg, painel_alt), width=3, border_radius=12)

            desenhar_texto_estilizado(
                tela,
                fonte_grande,
                "FIM DE JOGO",
                (255, 65, 65),
                LARGURA // 2,
                painel_y + 24,
                espessura_borda=3,
                sombra_offset=5,
                centralizar=True,
            )

            desenhar_texto_estilizado(
                tela,
                fonte,
                f"SUA PONTUACAO: {jogador.pontos}",
                (255, 230, 80),
                LARGURA // 2,
                painel_y + 78,
                espessura_borda=2,
                sombra_offset=3,
                centralizar=True,
            )

            desenhar_texto_estilizado(
                tela,
                fonte,
                "--- TOP 5 RECORDES ---",
                (150, 220, 255),
                LARGURA // 2,
                painel_y + 118,
                espessura_borda=2,
                sombra_offset=2,
                centralizar=True,
            )

            for idx in range(5):
                valor = recordes[idx] if idx < len(recordes) else 0
                cor_linha = (255, 215, 0) if idx == 0 else BRANCO
                texto_rank = f"{idx + 1}.  {valor} PTS"
                desenhar_texto_estilizado(
                    tela,
                    fonte,
                    texto_rank,
                    cor_linha,
                    LARGURA // 2,
                    painel_y + 148 + (idx * 26),
                    espessura_borda=2,
                    sombra_offset=2,
                    centralizar=True,
                )

            y_rodape = painel_y + 298
            t_antes = fonte.render("PRESSIONE ", False, BRANCO)
            t_tecla = fonte.render(" R ", False, PRETO)
            t_depois = fonte.render(" PARA REINICIAR", False, BRANCO)

            larg_total = t_antes.get_width() + t_tecla.get_width() + 12 + t_depois.get_width()
            inicio_x = LARGURA // 2 - larg_total // 2

            desenhar_texto_estilizado(tela, fonte, "PRESSIONE", BRANCO, inicio_x, y_rodape, espessura_borda=2, sombra_offset=3)

            rect_r = pygame.Rect(
                inicio_x + t_antes.get_width() + 4,
                y_rodape - 5,
                t_tecla.get_width() + 8,
                t_tecla.get_height() + 10,
            )
            pygame.draw.rect(tela, (0, 0, 0), rect_r.move(3, 3), border_radius=5)
            pygame.draw.rect(tela, (255, 215, 40), rect_r, border_radius=5)
            pygame.draw.rect(tela, BRANCO, rect_r, width=2, border_radius=5)
            tela.blit(t_tecla, (rect_r.x + 4, rect_r.y + 5))

            desenhar_texto_estilizado(tela, fonte, "PARA REINICIAR", BRANCO, rect_r.right + 8, y_rodape, espessura_borda=2, sombra_offset=3)

        pygame.display.flip()


def main():
    pygame.mixer.pre_init(44100, -16, 2, 512)
    pygame.init()
    tela = pygame.display.set_mode((LARGURA, ALTURA))
    pygame.display.set_caption("Lule: contra todes")

    #Logo do jogo no executável
    caminho_icone_janela = caminho_recurso(os.path.join("assets", "logo", "logo.png"))
    if os.path.exists(caminho_icone_janela):
        icone_janela = pygame.image.load(caminho_icone_janela).convert_alpha()
        pygame.display.set_icon(icone_janela)

    relogio = pygame.time.Clock()

    volume_atual = 0.7
    sons = carregar_audio(volume_inicial=volume_atual)
    icones = carregar_icones()

    caminho_fonte = encontrar_arquivo(["assets/fontes/pixel.ttf", "fontes/pixel.ttf"])
    if caminho_fonte:
        fonte = pygame.font.Font(caminho_fonte, 14)
        fonte_media = pygame.font.Font(caminho_fonte, 20)
        fonte_grande = pygame.font.Font(caminho_fonte, 30)
    else:
        fonte = pygame.font.SysFont("arial", 18, bold=True)
        fonte_media = pygame.font.SysFont("arial", 24, bold=True)
        fonte_grande = pygame.font.SysFont("arial", 34, bold=True)

    volume_atual = tela_inicio(tela, relogio, fonte, fonte_media, icones, sons, volume_atual)

    while True:
        volume_atual = iniciar_partida(
            tela, relogio, fonte, fonte_media, fonte_grande, icones, sons, volume_atual
        )


if __name__ == "__main__":
    main()