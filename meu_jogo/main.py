import pygame
import sys
import random
import json
import os

# ==============================================================================
# PARTE 1: LÓGICA DO CRIADOR DE PERSONAGEM (O "BACK-END")
# ==============================================================================

ARQUIVO_PERSONAGENS = "personagens.json"

class Raca:
    def __init__(self, nome, bonus_atributos, movimento, infravisao, alinhamento, habilidades):
        self.nome = nome
        self.bonus_atributos = bonus_atributos
        self.movimento = movimento
        self.infravisao = infravisao
        self.alinhamento = alinhamento
        self.habilidades = habilidades

    def aplicar_bonus(self, atributos):
        atributos_atualizados = atributos.copy()
        for attr, bonus in self.bonus_atributos.items():
            if attr in atributos_atualizados:
                atributos_atualizados[attr] += bonus
        return atributos_atualizados

RAÇAS = {
    "Humano": Raca("Humano", {}, 6, 0, "Variável", ["Adaptabilidade"]),
    "Elfo": Raca("Elfo", {"Destreza": 2, "Inteligência": 1}, 6, 3, "Neutro", ["Visão aguçada"]),
    "Anão": Raca("Anão", {"Constituição": 2, "Força": 1}, 5, 3, "Leal", ["Resistência a venenos"]),
    "Halfling": Raca("Halfling", {"Destreza": 2, "Carisma": 1}, 5, 0, "Bom", ["Sorte", "Furtividade"])
}

class Classe:
    def __init__(self, nome, atributos_principais, habilidades):
        self.nome = nome
        self.atributos_principais = atributos_principais
        self.habilidades = habilidades

CLASSES = {
    "Guerreiro": Classe("Guerreiro", ["Força", "Constituição"], ["Ataque físico", "Uso de armas pesadas"]),
    "Ladrão": Classe("Ladrão", ["Destreza"], ["Furtividade", "Abrir fechaduras"]),
    "Mago": Classe("Mago", ["Inteligência"], ["Magias", "Conjuração"])
}

class Personagem:
    def __init__(self, nome, atributos, raca=None, classe=None):
        self.nome = nome
        self.atributos = atributos
        self.raca = raca
        self.classe = classe

    def aplicar_bonus_raca(self):
        if self.raca:
            self.atributos = self.raca.aplicar_bonus(self.atributos)

    def salvar(self):
        personagens = {}
        if os.path.exists(ARQUIVO_PERSONAGENS) and os.path.getsize(ARQUIVO_PERSONAGENS) > 0:
            with open(ARQUIVO_PERSONAGENS, "r") as f:
                try: personagens = json.load(f)
                except json.JSONDecodeError: personagens = {}
        
        personagens[self.nome] = {
            "atributos": self.atributos,
            "raca": self.raca.nome if self.raca else None,
            "classe": self.classe.nome if self.classe else None
        }
        with open(ARQUIVO_PERSONAGENS, "w") as f:
            json.dump(personagens, f, indent=4)

    @staticmethod
    def carregar(nome):
        if not os.path.exists(ARQUIVO_PERSONAGENS): return None
        with open(ARQUIVO_PERSONAGENS, "r") as f:
            personagens = json.load(f)
        dados = personagens.get(nome)
        if not dados: return None
        
        raca_obj = RAÇAS.get(dados.get("raca"))
        classe_obj = CLASSES.get(dados.get("classe"))
        return Personagem(nome, dados["atributos"], raca_obj, classe_obj)

    @staticmethod
    def listar_personagens():
        if not os.path.exists(ARQUIVO_PERSONAGENS) or os.path.getsize(ARQUIVO_PERSONAGENS) == 0:
            return []
        with open(ARQUIVO_PERSONAGENS, "r") as f:
            return list(json.load(f).keys())

class DistribuidorAtributos:
    LISTA_ATRIBUTOS = ["Força", "Destreza", "Constituição", "Inteligência", "Sabedoria", "Carisma"]
    
    @staticmethod
    def rolar_3d6(): return sum(random.randint(1, 6) for _ in range(3))

    @staticmethod
    def rolar_4d6_descarta_menor():
        rolagens = [random.randint(1, 6) for _ in range(4)]
        rolagens.remove(min(rolagens))
        return sum(rolagens)

    @staticmethod
    def estilo_classico():
        return {attr: DistribuidorAtributos.rolar_3d6() for attr in DistribuidorAtributos.LISTA_ATRIBUTOS}

    @staticmethod
    def rolar_valores_para_distribuir(metodo='3d6'):
        func_rolagem = DistribuidorAtributos.rolar_3d6 if metodo == '3d6' else DistribuidorAtributos.rolar_4d6_descarta_menor
        return sorted([func_rolagem() for _ in range(6)], reverse=True)

# ==============================================================================
# PARTE 2: LÓGICA DO JOGO PYGAME E DA INTERFACE GRÁFICA
# ==============================================================================

pygame.init()

# ---- Configurações Gráficas ----
LARGURA, ALTURA = 800, 600
tela = pygame.display.set_mode((LARGURA, ALTURA))
pygame.display.set_caption("Criador de Personagens e Aventura")
clock = pygame.time.Clock()
BRANCO, PRETO, CINZA, CINZA_CLARO, VERDE, AZUL_ESCURO, AMARELO = (255, 255, 255), (0, 0, 0), (100, 100, 100), (170, 170, 170), (108, 179, 63), (25, 25, 112), (255, 255, 0)

# ---- Fontes ----
fonte_titulo = pygame.font.Font(None, 74)
fonte_normal = pygame.font.Font(None, 50)
fonte_pequena = pygame.font.Font(None, 32)
fonte_micro = pygame.font.Font(None, 24)

# ---- Variáveis de Estado ----
estado_do_jogo = 'menu'
personagem_escolhido = None
assets_carregados = False
assets = {}

# ---- Variáveis para Criação ----
passo_criacao = 'raca'
criacao_info = {}
input_box_ativo = False # <<< CORREÇÃO: Inicializa a variável fora do loop principal

def reiniciar_criacao():
    global passo_criacao, criacao_info, input_box_ativo
    passo_criacao = 'raca'
    criacao_info = {
        'raca': None, 'classe': None, 'nome': "", 
        'atributos': {}, 'valores_para_distribuir': []
    }
    input_box_ativo = False # <<< CORREÇÃO: Garante que a caixa de texto comece inativa

# ---- Funções de UI ----
def desenhar_texto(texto, fonte, cor, x, y, centro=True):
    text_surface = fonte.render(texto, True, cor)
    text_rect = text_surface.get_rect()
    if centro: text_rect.center = (x, y)
    else: text_rect.topleft = (x, y)
    tela.blit(text_surface, text_rect)

def desenhar_botao(texto, x, y, largura, altura, cor_inativa, cor_ativa, fonte=fonte_normal):
    rect = pygame.Rect(x, y, largura, altura)
    clicado = False
    cor_atual = cor_inativa
    if rect.collidepoint(pygame.mouse.get_pos()):
        cor_atual = cor_ativa
        if 'mouse_down' in eventos_frame and eventos_frame['mouse_down']:
            clicado = True
    pygame.draw.rect(tela, cor_atual, rect, border_radius=8)
    desenhar_texto(texto, fonte, BRANCO, rect.centerx, rect.centery)
    return clicado

# ---- Funções do Jogo Principal ----
def carregar_assets_jogo():
    global assets, assets_carregados
    if assets_carregados: return True
    try:
        TILE_SIZE = 32
        assets['sprite_parado'] = pygame.transform.scale(pygame.image.load("New Piskel (4).png").convert_alpha(), (60, 60))
        sprite1 = pygame.transform.scale(pygame.image.load("New Piskel (5).png").convert_alpha(), (60, 60))
        sprite2 = pygame.transform.scale(pygame.image.load("New Piskel (6).png").convert_alpha(), (60, 60))
        assets['sprites_andando'] = [sprite1, sprite2]
        
        assets['tiles'] = {
            "0": pygame.transform.scale(pygame.image.load("grama.png").convert_alpha(), (TILE_SIZE, TILE_SIZE)),
            "1": pygame.transform.scale(pygame.image.load("New Piskel (3).png").convert_alpha(), (TILE_SIZE, TILE_SIZE)),
            "2": pygame.transform.scale(pygame.image.load("tree.png").convert_alpha(), (TILE_SIZE, TILE_SIZE)),
            "3": pygame.transform.scale(pygame.image.load("New Piskel (7).png").convert_alpha(), (TILE_SIZE, TILE_SIZE)),
            "4": pygame.transform.scale(pygame.image.load("grama.png").convert_alpha(), (TILE_SIZE, TILE_SIZE)),
        }
        
        with open("mapa_com_caminhos_estilo_pokemon.txt", "r") as f:
            assets['mapa'] = [linha.strip().split() for linha in f.readlines()]
        
        assets['MAP_WIDTH'] = len(assets['mapa'][0]) * TILE_SIZE
        assets['MAP_HEIGHT'] = len(assets['mapa']) * TILE_SIZE
        assets_carregados = True
        return True
    except (pygame.error, FileNotFoundError) as e:
        tela.fill(AZUL_ESCURO)
        desenhar_texto("Erro ao carregar arquivos do jogo!", fonte_normal, (255,100,100), LARGURA/2, ALTURA/2 - 50)
        desenhar_texto("Verifique se as imagens e o mapa estão na pasta.", fonte_pequena, BRANCO, LARGURA/2, ALTURA/2)
        desenhar_texto(f"{e}", fonte_pequena, CINZA, LARGURA/2, ALTURA/2 + 50)
        pygame.display.update()
        pygame.time.wait(5000)
        return False

def rodar_jogo(personagem_jogador):
    x, y, velocidade = 350.0, 250.0, 5
    popup_ativo = False
    sprite_atual, tempo_animacao, ultimo_tempo = 0, 200, pygame.time.get_ticks()
    
    mapa_local = [row[:] for row in assets['mapa']]
    
    rodando = True
    while rodando:
        for evento in pygame.event.get():
            if evento.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if evento.type == pygame.KEYDOWN:
                if evento.key == pygame.K_ESCAPE:
                    rodando = False
                if popup_ativo:
                    tile_col = int(x // 32)
                    tile_row = int(y // 32)
                    if evento.key == pygame.K_y:
                        if 0 <= tile_row < len(mapa_local) and 0 <= tile_col < len(mapa_local[0]):
                            mapa_local[tile_row][tile_col] = "4"
                        popup_ativo = False
                    elif evento.key == pygame.K_n:
                        popup_ativo = False

        if not popup_ativo:
            teclas = pygame.key.get_pressed()
            movendo = False
            if teclas[pygame.K_UP]: y -= velocidade; movendo = True
            if teclas[pygame.K_DOWN]: y += velocidade; movendo = True
            if teclas[pygame.K_LEFT]: x -= velocidade; movendo = True
            if teclas[pygame.K_RIGHT]: x += velocidade; movendo = True

            personagem_atual = assets['sprite_parado']
            if movendo:
                tempo_atual = pygame.time.get_ticks()
                if tempo_atual - ultimo_tempo > tempo_animacao:
                    sprite_atual = (sprite_atual + 1) % len(assets['sprites_andando'])
                    ultimo_tempo = tempo_atual
                personagem_atual = assets['sprites_andando'][sprite_atual]
        else:
            personagem_atual = assets['sprite_parado']

        camera_x = max(0, min(x - LARGURA // 2, assets['MAP_WIDTH'] - LARGURA))
        camera_y = max(0, min(y - ALTURA // 2, assets['MAP_HEIGHT'] - ALTURA))

        tile_col = int(x // 32)
        tile_row = int(y // 32)
        if 0 <= tile_row < len(mapa_local) and 0 <= tile_col < len(mapa_local[0]):
            if mapa_local[tile_row][tile_col] == "3" and not popup_ativo:
                popup_ativo = True
        
        tela.fill(PRETO)
        for r, linha in enumerate(mapa_local):
            for c, valor in enumerate(linha):
                if valor in assets['tiles']:
                    tela.blit(assets['tiles'][valor], (c * 32 - camera_x, r * 32 - camera_y))
        
        tela.blit(personagem_atual, (x - camera_x - 30, y - camera_y - 30))
        
        pygame.draw.rect(tela, (0,0,0,150), (0,0,LARGURA, 50))
        desenhar_texto(f"Herói: {personagem_jogador.nome}", fonte_pequena, BRANCO, 10, 25, centro=False)
        desenhar_texto(f"Classe: {personagem_jogador.classe.nome}", fonte_pequena, BRANCO, 250, 25, centro=False)
        desenhar_texto(f"Raça: {personagem_jogador.raca.nome}", fonte_pequena, BRANCO, 450, 25, centro=False)
        desenhar_texto("ESC para sair", fonte_pequena, CINZA_CLARO, LARGURA - 120, 25, centro=False)
        
        if popup_ativo:
            popup_rect = pygame.Rect(LARGURA/2 - 225, ALTURA/2 - 75, 450, 150)
            pygame.draw.rect(tela, AZUL_ESCURO, popup_rect, border_radius=10)
            pygame.draw.rect(tela, BRANCO, popup_rect, 3, border_radius=10)
            desenhar_texto("Você encontrou um baú!", fonte_normal, BRANCO, LARGURA/2, ALTURA/2 - 25)
            desenhar_texto("Pressione [Y] para abrir ou [N] para ignorar", fonte_pequena, CINZA_CLARO, LARGURA/2, ALTURA/2 + 25)
        
        pygame.display.update()
        clock.tick(60)

# ==============================================================================
# LOOP PRINCIPAL QUE GERENCIA AS TELAS
# ==============================================================================
while True:
    eventos = pygame.event.get()
    eventos_frame = {'mouse_down': False}
    for evento in eventos:
        if evento.type == pygame.QUIT: pygame.quit(); sys.exit()
        if evento.type == pygame.MOUSEBUTTONDOWN and evento.button == 1:
            eventos_frame['mouse_down'] = True

    tela.fill(AZUL_ESCURO)

    if estado_do_jogo == 'menu':
        desenhar_texto("Aventura RPG", fonte_titulo, BRANCO, LARGURA/2, ALTURA/4)
        if desenhar_botao("Criar Novo Herói", LARGURA/2 - 200, ALTURA/2, 400, 70, CINZA, CINZA_CLARO):
            estado_do_jogo = 'criar_personagem'
            reiniciar_criacao()
        if desenhar_botao("Carregar Herói", LARGURA/2 - 200, ALTURA/2 + 100, 400, 70, CINZA, CINZA_CLARO):
            estado_do_jogo = 'carregar_personagem'
    
    elif estado_do_jogo == 'carregar_personagem':
        desenhar_texto("Escolha seu Herói", fonte_titulo, BRANCO, LARGURA/2, 100)
        lista_p = Personagem.listar_personagens()
        if not lista_p:
            desenhar_texto("Nenhum personagem salvo.", fonte_normal, BRANCO, LARGURA/2, ALTURA/2)
        
        for i, nome in enumerate(lista_p):
            if desenhar_botao(nome, LARGURA/2 - 150, 200 + i * 70, 300, 50, CINZA, CINZA_CLARO):
                personagem_escolhido = Personagem.carregar(nome)
                if carregar_assets_jogo():
                    estado_do_jogo = 'jogando'

        if desenhar_botao("Voltar", LARGURA/2 - 100, ALTURA - 80, 200, 50, CINZA, CINZA_CLARO):
            estado_do_jogo = 'menu'
            
    elif estado_do_jogo == 'criar_personagem':
        if passo_criacao == 'raca':
            desenhar_texto("Escolha sua Raça", fonte_titulo, BRANCO, LARGURA/2, 100)
            for i, raca_nome in enumerate(RAÇAS.keys()):
                if desenhar_botao(raca_nome, LARGURA/2 - 150, 200 + i * 70, 300, 50, CINZA, CINZA_CLARO):
                    criacao_info['raca'] = raca_nome
                    passo_criacao = 'classe'

        elif passo_criacao == 'classe':
            desenhar_texto("Escolha sua Classe", fonte_titulo, BRANCO, LARGURA/2, 100)
            for i, classe_nome in enumerate(CLASSES.keys()):
                if desenhar_botao(classe_nome, LARGURA/2 - 150, 200 + i * 70, 300, 50, CINZA, CINZA_CLARO):
                    criacao_info['classe'] = classe_nome
                    passo_criacao = 'nome'
        
        elif passo_criacao == 'nome':
            desenhar_texto("Digite o Nome do Herói", fonte_titulo, BRANCO, LARGURA/2, 100)
            input_rect = pygame.Rect(LARGURA/2 - 200, ALTURA/2 - 35, 400, 70)
            
            for evento in eventos:
                if evento.type == pygame.MOUSEBUTTONDOWN:
                    # <<< CORREÇÃO: A variável `input_box_ativo` agora é global e é modificada aqui
                    if input_rect.collidepoint(evento.pos):
                        input_box_ativo = True
                    else:
                        input_box_ativo = False
                if evento.type == pygame.KEYDOWN and input_box_ativo:
                    if evento.key == pygame.K_RETURN and len(criacao_info['nome']) > 0:
                        passo_criacao = 'metodo_atributos'
                    elif evento.key == pygame.K_BACKSPACE:
                        criacao_info['nome'] = criacao_info['nome'][:-1]
                    elif len(criacao_info['nome']) < 20:
                        criacao_info['nome'] += evento.unicode
            
            pygame.draw.rect(tela, BRANCO, input_rect)
            pygame.draw.rect(tela, VERDE if input_box_ativo else CINZA_CLARO, input_rect, 3)
            desenhar_texto(criacao_info['nome'], fonte_normal, PRETO, LARGURA/2, ALTURA/2)
            desenhar_texto("Clique na caixa, digite e pressione ENTER", fonte_pequena, BRANCO, LARGURA/2, ALTURA/2 + 60)
        
        elif passo_criacao == 'metodo_atributos':
            desenhar_texto("Método de Atributos", fonte_titulo, BRANCO, LARGURA/2, 100)
            if desenhar_botao("Clássico (3d6)", LARGURA/2 - 250, 200, 500, 60, CINZA, CINZA_CLARO):
                criacao_info['atributos'] = DistribuidorAtributos.estilo_classico()
                passo_criacao = 'finalizar'
            desenhar_texto("Rolagem em ordem, para os puristas.", fonte_micro, CINZA_CLARO, LARGURA/2, 270)
            if desenhar_botao("Aventureiro (3d6)", LARGURA/2 - 250, 320, 500, 60, CINZA, CINZA_CLARO):
                criacao_info['valores_para_distribuir'] = DistribuidorAtributos.rolar_valores_para_distribuir('3d6')
                passo_criacao = 'distribuir_atributos'
            desenhar_texto("Role 6 valores e distribua como quiser.", fonte_micro, CINZA_CLARO, LARGURA/2, 390)
            if desenhar_botao("Heróico (4d6-menor)", LARGURA/2 - 250, 440, 500, 60, CINZA, CINZA_CLARO):
                criacao_info['valores_para_distribuir'] = DistribuidorAtributos.rolar_valores_para_distribuir('4d6')
                passo_criacao = 'distribuir_atributos'
            desenhar_texto("Valores mais altos para grandes heróis.", fonte_micro, CINZA_CLARO, LARGURA/2, 510)
        
        elif passo_criacao == 'distribuir_atributos':
            desenhar_texto("Distribua seus Pontos", fonte_titulo, BRANCO, LARGURA/2, 80)
            desenhar_texto("Valores para alocar:", fonte_pequena, CINZA_CLARO, LARGURA/2, 150)
            valores_str = ' '.join(map(str, criacao_info['valores_para_distribuir']))
            desenhar_texto(valores_str, fonte_normal, AMARELO, LARGURA/2, 190)

            atributos_disponiveis = [attr for attr in DistribuidorAtributos.LISTA_ATRIBUTOS if attr not in criacao_info['atributos']]
            y_pos_inicial = 280
            for i, attr_nome in enumerate(DistribuidorAtributos.LISTA_ATRIBUTOS):
                y_pos = y_pos_inicial + (i // 2) * 70
                x_pos = LARGURA/2 - 160 if i % 2 == 0 else LARGURA/2 + 160
                valor_atual = criacao_info['atributos'].get(attr_nome, '-')
                
                if attr_nome in atributos_disponiveis:
                    if desenhar_botao(f"{attr_nome}: --", x_pos - 150, y_pos, 300, 50, CINZA, VERDE, fonte=fonte_pequena):
                        if criacao_info['valores_para_distribuir']:
                            valor = criacao_info['valores_para_distribuir'].pop(0)
                            criacao_info['atributos'][attr_nome] = valor
                else:
                    pygame.draw.rect(tela, AZUL_ESCURO, (x_pos - 150, y_pos, 300, 50), border_radius=8)
                    desenhar_texto(f"{attr_nome}: {valor_atual}", fonte_pequena, BRANCO, x_pos, y_pos + 25)

            if not criacao_info['valores_para_distribuir']:
                desenhar_texto("Distribuição completa!", fonte_normal, VERDE, LARGURA/2, 520)
                if desenhar_botao("Confirmar", LARGURA/2 - 100, 550, 200, 40, CINZA, CINZA_CLARO):
                    passo_criacao = 'finalizar'

        elif passo_criacao == 'finalizar':
            if personagem_escolhido is None:
                raca_obj = RAÇAS[criacao_info['raca']]
                classe_obj = CLASSES[criacao_info['classe']]
                personagem_temp = Personagem(criacao_info['nome'], criacao_info['atributos'], raca_obj, classe_obj)
                personagem_temp.aplicar_bonus_raca()
                personagem_temp.salvar()
                personagem_escolhido = personagem_temp

            desenhar_texto("Herói Criado!", fonte_titulo, BRANCO, LARGURA/2, 80)
            desenhar_texto(f"Nome: {personagem_escolhido.nome}", fonte_normal, BRANCO, LARGURA/2, 180)
            desenhar_texto(f"Raça: {personagem_escolhido.raca.nome} | Classe: {personagem_escolhido.classe.nome}", fonte_pequena, BRANCO, LARGURA/2, 230)
            desenhar_texto("Atributos Finais (com bônus racial)", fonte_pequena, CINZA_CLARO, LARGURA/2, 280)
            y_pos = 320
            for i, (attr, val) in enumerate(personagem_escolhido.atributos.items()):
                 desenhar_texto(f"{attr}: {val}", fonte_pequena, BRANCO, LARGURA/2, y_pos + (i*30))
            
            if desenhar_botao("Iniciar Aventura!", LARGURA/2 - 200, ALTURA - 100, 400, 70, CINZA, VERDE):
                 if carregar_assets_jogo():
                    estado_do_jogo = 'jogando'

    elif estado_do_jogo == 'jogando':
        rodar_jogo(personagem_escolhido)
        estado_do_jogo = 'menu'
        personagem_escolhido = None

    pygame.display.update()
    clock.tick(60)