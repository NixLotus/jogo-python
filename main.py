import pygame
import sys
import math
import array
import random

# Inicialização do Pygame e Mixer de Áudio
pygame.mixer.pre_init(22050, -16, 1, 512)
pygame.init()

# Configurações da Tela
LARGURA, ALTURA = 800, 600
TELA = pygame.display.set_mode((LARGURA, ALTURA))
pygame.display.set_caption("RPG Retrô - Desafio Colégio André Andreatta")
CLOCK = pygame.time.Clock()
FPS = 60

# Paleta de Cores Retrô
PRETO = (20, 20, 25)
BRANCO = (245, 245, 245)
GRAMA = (56, 142, 60)
GRAMA_ESCURA = (46, 125, 50)
TERRA = (188, 143, 98)
PEDRA = (97, 97, 97)
PEDRA_ESCURA = (66, 66, 66)
AGUA = (30, 136, 229)
OURO = (255, 213, 79)
VERMELHO = (211, 47, 47)
ROXO = (123, 31, 162)
AZUL_CLARO = (79, 195, 247)
MARROM = (109, 76, 65)

# Fontes
FONTE_PIXEL = pygame.font.SysFont("Courier New", 20, bold=True)
FONTE_GRANDE = pygame.font.SysFont("Courier New", 36, bold=True)
FONTE_DIALOGO = pygame.font.SysFont("Courier New", 18, bold=True)

# ==========================================
# GERADOR DE SONS 8-BIT (PONTO EXTRA: SONS)
# ==========================================
def gerar_som(frequencia, duracao, tipo="quadrada", volume=0.2):
    sample_rate = 22050
    n_samples = int(sample_rate * duracao)
    buf = array.array("h", [0] * n_samples)
    amplitude = int(32767 * volume)
    
    for i in range(n_samples):
        t = i / sample_rate
        if tipo == "quadrada":
            val = amplitude if math.sin(2 * math.pi * frequencia * t) >= 0 else -amplitude
        elif tipo == "ruido":
            val = random.randint(-amplitude, amplitude)
        else:
            val = int(amplitude * math.sin(2 * math.pi * frequencia * t))
        # Fade out rápido no final para evitar estalos
        if i > n_samples * 0.8:
            val = int(val * (1 - (i - n_samples * 0.8) / (n_samples * 0.2)))
        buf[i] = val
    return pygame.mixer.Sound(buffer=buf)

SOM_ESPADA = gerar_som(320, 0.12, "ruido", 0.25)
SOM_MOEDA = gerar_som(880, 0.15, "quadrada", 0.2)
SOM_DANO = gerar_som(140, 0.2, "ruido", 0.3)
SOM_VITORIA = gerar_som(587, 0.4, "quadrada", 0.25)
SOM_DIALOGO = gerar_som(440, 0.05, "quadrada", 0.1)

# ==========================================
# GERADOR DE PIXEL ART (REQUISITO: PIXEL ART)
# ==========================================
def criar_sprite(matriz, mapa_cores, escala=4):
    altura = len(matriz)
    largura = len(matriz[0])
    surf = pygame.Surface((largura * escala, altura * escala), pygame.SRCALPHA)
    for y, linha in enumerate(matriz):
        for x, char in enumerate(linha):
            if char in mapa_cores:
                pygame.draw.rect(surf, mapa_cores[char], (x * escala, y * escala, escala, escala))
    return surf

CORES_SPRITES = {
    'P': (40, 25, 20),     # Contorno / Cabelo
    'F': (255, 204, 170),  # Pele
    'A': (33, 150, 243),   # Camisa Azul Herói
    'C': (121, 85, 72),    # Calça / Bota
    'R': (142, 36, 170),   # Manto Mago
    'B': (236, 239, 241),  # Barba Mago / Olho
    'V': (229, 57, 53),    # Monstro / Chefão
    'L': (118, 255, 3),    # Slime Verde
    'O': (255, 193, 7),    # Ouro / Coroa
    'G': (158, 158, 158)   # Espada
}

SPRITE_HEROI = criar_sprite([
    "..PPPP..",
    ".PPPPPP.",
    ".PFFFFP.",
    ".PFBFPF.",
    "..AAAA..",
    ".FAAAAF.",
    ".FAAAAF.",
    "..CCCC..",
    "..C..C..",
    ".CC..CC."
], CORES_SPRITES, escala=4)

SPRITE_MAGO = criar_sprite([
    "...RR...",
    "..RRRR..",
    ".RRRRRR.",
    "RRRRRRRR",
    ".PFFFFP.",
    ".PBBBBP.",
    ".RBBBBR.",
    "RRRRRRRR",
    "RRRRRRRR",
    ".RR..RR."
], CORES_SPRITES, escala=4)

SPRITE_SLIME = criar_sprite([
    "........",
    "........",
    "..LLLL..",
    ".LLLLLL.",
    "LLPLLLPL",
    "LLLLLLLL",
    "LLLLLLLL",
    ".LLLLLL."
], CORES_SPRITES, escala=4)

SPRITE_CHEFAO = criar_sprite([
    ".O.OO.O.",
    ".OOOOOO.",
    "VVVVVVVV",
    "VPBVVPBV",
    "VVVVVVVV",
    "VVPPPPVV",
    "VVVVVVVV",
    "VV.VV.VV",
    "VV.VV.VV",
    "PP....PP"
], CORES_SPRITES, escala=7)

SPRITE_MOEDA = criar_sprite([
    ".OOOO.",
    "OOOOOO",
    "OOFOOO",
    "OOFOOO",
    "OOOOOO",
    ".OOOO."
], CORES_SPRITES, escala=4)

# ==========================================
# CLASSES DO JOGO
# ==========================================
class Jogador:
    def __init__(self, x, y):
        self.rect = pygame.Rect(x, y, 32, 40)
        self.velocidade = 4
        self.vidas = 5
        self.vidas_max = 5
        self.pontos = 0
        self.direcao = "baixo"
        self.atacando = 0
        self.invulneravel = 0

    def mover(self, teclas, paredes):
        dx, dy = 0, 0
        if teclas[pygame.K_LEFT] or teclas[pygame.K_a]:
            dx = -self.velocidade
            self.direcao = "esquerda"
        elif teclas[pygame.K_RIGHT] or teclas[pygame.K_d]:
            dx = self.velocidade
            self.direcao = "direita"
        if teclas[pygame.K_UP] or teclas[pygame.K_w]:
            dy = -self.velocidade
            self.direcao = "cima"
        elif teclas[pygame.K_DOWN] or teclas[pygame.K_s]:
            dy = self.velocidade
            self.direcao = "baixo"

        # Colisão X
        self.rect.x += dx
        for parede in paredes:
            if self.rect.colliderect(parede):
                if dx > 0: self.rect.right = parede.left
                if dx < 0: self.rect.left = parede.right

        # Colisão Y
        self.rect.y += dy
        for parede in paredes:
            if self.rect.colliderect(parede):
                if dy > 0: self.rect.bottom = parede.top
                if dy < 0: self.rect.top = parede.bottom

        # Limites da tela
        self.rect.clamp_ip(pygame.Rect(0, 50, LARGURA, ALTURA - 50))

    def atacar(self):
        if self.atacando == 0:
            self.atacando = 12
            SOM_ESPADA.play()

    def get_hitbox_espada(self):
        if self.atacando <= 0:
            return None
        if self.direcao == "direita":
            return pygame.Rect(self.rect.right, self.rect.y + 5, 30, 30)
        elif self.direcao == "esquerda":
            return pygame.Rect(self.rect.left - 30, self.rect.y + 5, 30, 30)
        elif self.direcao == "cima":
            return pygame.Rect(self.rect.x + 2, self.rect.top - 30, 30, 30)
        else:
            return pygame.Rect(self.rect.x + 2, self.rect.bottom, 30, 30)

    def desenhar(self, tela):
        if self.invulneravel > 0:
            self.invulneravel -= 1
            if self.invulneravel % 6 < 3:
                return
        tela.blit(SPRITE_HEROI, (self.rect.x, self.rect.y))
        
        if self.atacando > 0:
            self.atacando -= 1
            espada = self.get_hitbox_espada()
            if espada:
                pygame.draw.rect(tela, BRANCO, espada, border_radius=4)
                pygame.draw.rect(tela, AZUL_CLARO, espada, 2, border_radius=4)


class Inimigo:
    def __init__(self, x, y, eh_chefao=False):
        self.eh_chefao = eh_chefao
        if eh_chefao:
            self.rect = pygame.Rect(x, y, 56, 70)
            self.hp = 12
            self.hp_max = 12
            self.velocidade = 2.2
            self.sprite = SPRITE_CHEFAO
        else:
            self.rect = pygame.Rect(x, y, 32, 32)
            self.hp = 2
            self.hp_max = 2
            self.velocidade = 1.6
            self.sprite = SPRITE_SLIME
        self.cooldown_dano = 0

    def atualizar(self, jogador, paredes):
        if self.cooldown_dano > 0:
            self.cooldown_dano -= 1

        # Persegue o jogador se estiver perto
        dist_x = jogador.rect.centerx - self.rect.centerx
        dist_y = jogador.rect.centery - self.rect.centery
        distancia = math.hypot(dist_x, dist_y)

        alcance = 450 if self.eh_chefao else 260
        if 0 < distancia < alcance:
            vx = (dist_x / distancia) * self.velocidade
            vy = (dist_y / distancia) * self.velocidade
            
            self.rect.x += vx
            for p in paredes:
                if self.rect.colliderect(p):
                    self.rect.x -= vx
            self.rect.y += vy
            for p in paredes:
                if self.rect.colliderect(p):
                    self.rect.y -= vy

    def desenhar(self, tela):
        tela.blit(self.sprite, (self.rect.x, self.rect.y))
        # Barra de vida do Chefão
        if self.eh_chefao:
            largura_barra = 200
            x_barra = LARGURA // 2 - largura_barra // 2
            pygame.draw.rect(tela, PRETO, (x_barra - 2, 62, largura_barra + 4, 18))
            pygame.draw.rect(tela, VERMELHO, (x_barra, 64, int(largura_barra * (self.hp / self.hp_max)), 14))
            txt = FONTE_DIALOGO.render("CHEFÃO: REI SOMBRIO", True, BRANCO)
            tela.blit(txt, (LARGURA // 2 - txt.get_width() // 2, 82))


# ==========================================
# CONFIGURAÇÃO DAS FASES (PONTO EXTRA: FASES)
# ==========================================
def carregar_fase(numero_fase):
    paredes = []
    moedas = []
    inimigos = []
    npc_mago = None
    portal = None

    if numero_fase == 1:
        # Fase 1: Vila e Floresta
        paredes = [
            pygame.Rect(80, 110, 140, 100),   # Casa da Vila
            pygame.Rect(580, 380, 150, 140),  # Lago
            pygame.Rect(340, 220, 40, 140),   # Muro de pedra
        ]
        npc_mago = pygame.Rect(260, 150, 32, 40)
        moedas = [
            pygame.Rect(120, 480, 24, 24),
            pygame.Rect(420, 130, 24, 24),
            pygame.Rect(680, 140, 24, 24),
            pygame.Rect(480, 460, 24, 24),
        ]
        inimigos = [
            Inimigo(450, 300),
            Inimigo(650, 240),
            Inimigo(220, 450),
        ]
        portal = pygame.Rect(730, 280, 40, 60)

    elif numero_fase == 2:
        # Fase 2: Masmorra do Chefão
        paredes = [
            pygame.Rect(180, 160, 50, 50),
            pygame.Rect(180, 400, 50, 50),
            pygame.Rect(570, 160, 50, 50),
            pygame.Rect(570, 400, 50, 50),
        ]
        moedas = [
            pygame.Rect(100, 100, 24, 24),
            pygame.Rect(100, 500, 24, 24),
            pygame.Rect(680, 100, 24, 24),
            pygame.Rect(680, 500, 24, 24),
        ]
        inimigos = [
            Inimigo(550, 280, eh_chefao=True),
            Inimigo(400, 130),
            Inimigo(400, 480),
        ]

    return paredes, moedas, inimigos, npc_mago, portal


# ==========================================
# LOOP PRINCIPAL DO JOGO
# ==========================================
def main():
    estado = "MENU"  # MENU, JOGANDO, GAME_OVER, VITORIA
    jogador = Jogador(100, 280)
    fase_atual = 1
    paredes, moedas, inimigos, npc_mago, portal = carregar_fase(fase_atual)
    mensagem_dialogo = ""
    timer_dialogo = 0

    while True:
        CLOCK.tick(FPS)
        for evento in pygame.event.get():
            if evento.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

            if evento.type == pygame.KEYDOWN:
                if estado == "MENU" and evento.key == pygame.K_RETURN:
                    estado = "JOGANDO"
                    SOM_MOEDA.play()
                elif estado in ["GAME_OVER", "VITORIA"] and evento.key == pygame.K_r:
                    jogador = Jogador(100, 280)
                    fase_atual = 1
                    paredes, moedas, inimigos, npc_mago, portal = carregar_fase(fase_atual)
                    estado = "JOGANDO"
                elif estado == "JOGANDO":
                    if evento.key == pygame.K_SPACE:
                        jogador.atacar()
                    elif evento.key == pygame.K_e and npc_mago:
                        if jogador.rect.inflate(50, 50).colliderect(npc_mago):
                            SOM_DIALOGO.play()
                            mensagem_dialogo = "Mago: Derrote os Slimes e entre no portal à direita!"
                            timer_dialogo = 180

        # ==========================================
        # TELA DE MENU
        # ==========================================
        if estado == "MENU":
            TELA.fill(PRETO)
            titulo = FONTE_GRANDE.render("A LENDA DO CÓDIGO RETRÔ", True, OURO)
            sub = FONTE_PIXEL.render("Colégio Estadual André Andreatta", True, BRANCO)
            instr1 = FONTE_PIXEL.render("WASD / Setas: Mover  |  ESPAÇO: Espada  |  E: Falar", True, AZUL_CLARO)
            iniciar = FONTE_PIXEL.render("Pressione ENTER para Iniciar", True, GRAMA)

            TELA.blit(titulo, (LARGURA // 2 - titulo.get_width() // 2, 160))
            TELA.blit(sub, (LARGURA // 2 - sub.get_width() // 2, 220))
            TELA.blit(SPRITE_HEROI, (LARGURA // 2 - 60, 280))
            TELA.blit(SPRITE_MAGO, (LARGURA // 2 + 20, 280))
            TELA.blit(instr1, (LARGURA // 2 - instr1.get_width() // 2, 370))
            TELA.blit(iniciar, (LARGURA // 2 - iniciar.get_width() // 2, 440))
            pygame.display.flip()
            continue

        # ==========================================
        # LÓGICA DE JOGO
        # ==========================================
        if estado == "JOGANDO":
            teclas = pygame.key.get_pressed()
            jogador.mover(teclas, paredes)

            # Coletar moedas
            for moeda in moedas[:]:
                if jogador.rect.colliderect(moeda):
                    moedas.remove(moeda)
                    jogador.pontos += 100
                    SOM_MOEDA.play()

            # Ataque de espada e colisão com inimigos
            espada = jogador.get_hitbox_espada()
            for inimigo in inimigos[:]:
                inimigo.atualizar(jogador, paredes)

                if espada and espada.colliderect(inimigo.rect) and inimigo.cooldown_dano == 0:
                    inimigo.hp -= 1
                    inimigo.cooldown_dano = 18
                    SOM_DANO.play()
                    if inimigo.hp <= 0:
                        jogador.pontos += 500 if inimigo.eh_chefao else 150
                        inimigos.remove(inimigo)

                if jogador.rect.colliderect(inimigo.rect) and jogador.invulneravel == 0:
                    jogador.vidas -= 1
                    jogador.invulneravel = 60
                    SOM_DANO.play()
                    if jogador.vidas <= 0:
                        estado = "GAME_OVER"

            # Verificar transição de fase ou vitória
            if fase_atual == 1 and portal and jogador.rect.colliderect(portal):
                if len(inimigos) == 0:
                    fase_atual = 2
                    jogador.rect.topleft = (80, 280)
                    paredes, moedas, inimigos, npc_mago, portal = carregar_fase(fase_atual)
                    SOM_VITORIA.play()
                    mensagem_dialogo = "FASE 2: Derrote o Rei Sombrio!"
                    timer_dialogo = 150
                else:
                    mensagem_dialogo = "Derrote todos os Slimes antes de entrar no portal!"
                    timer_dialogo = 90

            elif fase_atual == 2 and len(inimigos) == 0:
                SOM_VITORIA.play()
                estado = "VITORIA"

            # ==========================================
            # DESENHO DO CENÁRIO
            # ==========================================
            if fase_atual == 1:
                TELA.fill(GRAMA)
                # Caminho de terra
                pygame.draw.rect(TELA, TERRA, (60, 260, 700, 80))
                # Casa
                pygame.draw.rect(TELA, MARROM, paredes[0])
                pygame.draw.polygon(TELA, VERMELHO, [(70, 110), (150, 60), (230, 110)])
                # Lago
                pygame.draw.rect(TELA, AGUA, paredes[1], border_radius=15)
                # Muro
                pygame.draw.rect(TELA, PEDRA, paredes[2])
            else:
                TELA.fill(PEDRA_ESCURA)
                for p in paredes:
                    pygame.draw.rect(TELA, PEDRA, p)
                    pygame.draw.rect(TELA, PRETO, p, 3)

            # Portal
            if portal:
                cor_portal = ROXO if len(inimigos) == 0 else (80, 80, 80)
                pygame.draw.rect(TELA, cor_portal, portal, border_radius=12)
                pygame.draw.rect(TELA, BRANCO, portal, 2, border_radius=12)

            # NPC Mago
            if npc_mago:
                TELA.blit(SPRITE_MAGO, (npc_mago.x, npc_mago.y))
                if jogador.rect.inflate(60, 60).colliderect(npc_mago):
                    balao = FONTE_DIALOGO.render("[E] Falar", True, BRANCO)
                    TELA.blit(balao, (npc_mago.x - 20, npc_mago.y - 25))

            # Moedas, Inimigos e Jogador
            for moeda in moedas:
                TELA.blit(SPRITE_MOEDA, (moeda.x, moeda.y))
            for inimigo in inimigos:
                inimigo.desenhar(TELA)
            jogador.desenhar(TELA)

            # HUD Superior (Vidas, Pontuação e Fase)
            pygame.draw.rect(TELA, PRETO, (0, 0, LARGURA, 50))
            txt_vidas = FONTE_PIXEL.render(f"VIDAS: {'♥ ' * jogador.vidas}", True, VERMELHO)
            txt_pontos = FONTE_PIXEL.render(f"PONTOS: {jogador.pontos}", True, OURO)
            txt_fase = FONTE_PIXEL.render(f"FASE: {fase_atual}/2", True, BRANCO)
            TELA.blit(txt_vidas, (20, 14))
            TELA.blit(txt_pontos, (310, 14))
            TELA.blit(txt_fase, (650, 14))

            # Caixa de Diálogo
            if timer_dialogo > 0:
                timer_dialogo -= 1
                pygame.draw.rect(TELA, PRETO, (50, ALTURA - 65, LARGURA - 100, 50), border_radius=8)
                pygame.draw.rect(TELA, BRANCO, (50, ALTURA - 65, LARGURA - 100, 50), 2, border_radius=8)
                txt_d = FONTE_DIALOGO.render(mensagem_dialogo, True, BRANCO)
                TELA.blit(txt_d, (70, ALTURA - 48))

        # ==========================================
        # TELAS DE GAME OVER E VITÓRIA
        # ==========================================
        elif estado == "GAME_OVER":
            TELA.fill(PRETO)
            t1 = FONTE_GRANDE.render("FIM DE JOGO!", True, VERMELHO)
            t2 = FONTE_PIXEL.render(f"Pontuação Final: {jogador.pontos}", True, OURO)
            t3 = FONTE_PIXEL.render("Pressione R para jogar novamente", True, BRANCO)
            TELA.blit(t1, (LARGURA // 2 - t1.get_width() // 2, 220))
            TELA.blit(t2, (LARGURA // 2 - t2.get_width() // 2, 290))
            TELA.blit(t3, (LARGURA // 2 - t3.get_width() // 2, 350))

        elif estado == "VITORIA":
            TELA.fill(PRETO)
            t1 = FONTE_GRANDE.render("PARABÉNS! VOCÊ VENCEU!", True, OURO)
            t2 = FONTE_PIXEL.render(f"Pontuação Final: {jogador.pontos}", True, BRANCO)
            t3 = FONTE_PIXEL.render("Pressione R para jogar novamente", True, AZUL_CLARO)
            TELA.blit(t1, (LARGURA // 2 - t1.get_width() // 2, 220))
            TELA.blit(t2, (LARGURA // 2 - t2.get_width() // 2, 290))
            TELA.blit(t3, (LARGURA // 2 - t3.get_width() // 2, 350))

        pygame.display.flip()

if __name__ == "__main__":
    main()