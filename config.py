"""config.py: todos os parametros ajustaveis do jogo num unico lugar.

Para a arguicao (Momento 3): mude um valor aqui e rode `python main.py`.
Nenhum outro arquivo precisa ser tocado. Veja a secao "Ajustes rapidos"
do README.md para exemplos (velocidade do drone, garra, niveis, cores...).

Principio: parametros de jogabilidade/sensacao e estilo semantico (tamanhos de
fonte, cores) ficam aqui. Literais que definem a ARTE (geradores em texture.py)
e o SOM (sintese em audio.py) vivem em suas funcoes nomeadas, pois sao dados.
O layout de cada nivel fica em level.py.
"""

# ---------- Janela, laco e coordenadas do mundo (R05) ----------
WINDOW_WIDTH = 800
WINDOW_HEIGHT = 600
WINDOW_TITLE = "Cyber Delivery: Entrega no Setor 404"
COLOR_BG = (0.02, 0.02, 0.08, 1.0)          # cor de fundo (RGBA 0-1)
MAX_DELTA = 0.05                             # teto do delta time (s) p/ evitar saltos

# ---------- Drone: voo livre em 2D (R09, R10) ----------
DRONE_SPEED = 320                            # px/s em X e Y
BOOST_FACTOR = 1.9                           # multiplicador ao segurar SHIFT
DRONE_WIDTH = 64
DRONE_HEIGHT = 32
DRONE_START_X = 120                          # posicao inicial no comeco de cada nivel
DRONE_HITBOX = 0.8                           # fracao do sprite usada na colisao (R11)
DRONE_TILT_MAX = 15                          # graus de inclinacao ao subir/descer (R04)
DRONE_TILT_SMOOTH = 10                       # maior = assenta a inclinacao mais rapido
DRONE_FRAMES = 4                             # quadros do spritesheet do propulsor
DRONE_ANIM_FPS = 12                          # quadros/s da animacao do propulsor
DRONE_DAMAGE_BLINK_RATE = 30                 # piscadas/s ao sofrer dano (R03)
DRONE_DAMAGE_MIN = 0.3                       # canal G/B minimo do vermelho de dano (0-1)
DRONE_DAMAGE_GLOW = 0.3                      # brilho extra no pico da piscada

# ---------- Tela inicial: drone flutuando (R08) ----------
MENU_HOVER_DROP = 40                         # quanto o drone desce no menu (px)
MENU_HOVER_RATE = 2                          # velocidade do flutuar
MENU_HOVER_AMP = 10                          # amplitude do flutuar (px)

# ---------- Garra: transformacoes hierarquicas (desafio adicional) ----------
CLAW_MOUNT_Y = 18                            # distancia do centro do drone ate a base da garra (px)
CLAW_SPREAD = 9                              # afastamento lateral das hastes (px)
CLAW_PRONG_W = 8                             # largura de cada haste (px)
CLAW_PRONG_H = 24                            # comprimento de cada haste (px)
CLAW_OPEN_ANGLE = 34                         # graus de abertura de cada haste (garra aberta)
CLAW_ANIM_SPEED = 12                         # rapidez de abrir/fechar
CLAW_GLOW = 0.15                             # brilho das hastes
CLAW_GRAB_RANGE = 46                         # distancia da ponta da garra p/ pegar a caixa (px)

# ---------- Carga (caixas a coletar) ----------
BOX_SIZE = 34
BOX_PULSE_RATE = 4                           # velocidade do brilho pulsante (visibilidade)
BOX_GLOW_BASE = 0.15
BOX_GLOW_AMP = 0.15

# ---------- Ponto de entrega ----------
PAD_SIZE = 92
PAD_RANGE = 48                               # distancia p/ considerar a entrega concluida (px)
PAD_PULSE_RATE = 3                           # velocidade do brilho pulsante do pad
PAD_GLOW_BASE = 0.25
PAD_GLOW_AMP = 0.25

# ---------- Obstaculos (perigo nos niveis normais) ----------
OBSTACLE_SIZE = 48
OBSTACLE_HITBOX = 0.7
OBSTACLE_SPEED_MIN = 220                     # px/s (sorteado entre min e max)
OBSTACLE_SPEED_MAX = 320
OBSTACLE_SPIN = 60                           # graus/s de rotacao (R04)

# ---------- Surgimento e limites da tela ----------
SPAWN_X_MARGIN = 40                          # px a direita da tela onde os obstaculos surgem
SPAWN_Y_MARGIN = 40                          # margem vertical de surgimento (px)
DESPAWN_X = -60                              # x em que o obstaculo sai da tela e e removido

# ---------- Progresso e regras (R12, R13) ----------
START_LIVES = 3
INVULN_SECONDS = 1.5                         # invulnerabilidade apos tomar dano
SCORE_PER_DELIVERY = 100                     # pontos por caixa entregue
LEVEL_CLEAR_PAUSE = 1.6                      # s mostrando "Nivel concluido" antes do proximo

# ---------- Parallax: desafio grafico adicional ----------
# (nome da textura, lado do tile em px, velocidade em px/s).
# Camadas mais proximas (grid) rolam mais rapido que as distantes (space) -> profundidade.
PARALLAX_LAYERS = [("space", 256, 25), ("stars", 256, 80), ("grid", 128, 220)]
PARALLAX_MENU_BOOST = 0.4                    # fracao da velocidade enquanto esta no menu

# ---------- Particulas (faiscas, explosao, rastro do propulsor) ----------
PARTICLE_GRAVITY = -60                       # px/s^2 (puxa as particulas para baixo)
PARTICLE_LIFE = 0.7                          # vida base de uma faisca (s)
COLLECT_BURST = 16                           # faiscas ao entregar uma caixa
COLLECT_COLOR = (0.2, 1.0, 0.6)             # verde
COLLECT_SPEED = 180                          # px/s das faiscas de entrega
COLLECT_SIZE = 6                             # px
EXPLOSION_BURST = 28                         # fragmentos ao bater num obstaculo
EXPLOSION_COLOR = (1.0, 0.45, 0.1)          # laranja-fogo
EXPLOSION_SPEED = 260                        # px/s dos fragmentos
EXPLOSION_SIZE = 9                           # px
THRUST_COLOR = (0.1, 0.8, 1.0)              # ciano do rastro do propulsor
THRUST_COUNT = 2                             # faiscas por frame no rastro
THRUST_SPEED = 120                           # px/s do rastro (para tras)
THRUST_SIZE = 6                              # px
THRUST_LIFE = 0.3                            # s

# ---------- Audio (efeitos sonoros gerados por codigo) ----------
SOUND_ON = True                              # False desliga todo o som
MASTER_VOLUME = 0.5                          # volume geral: 0.0 (mudo) a 1.0

# ---------- Identificacao do projeto na tela inicial (R08) ----------
GAME_TITLE = "CYBER DELIVERY"
GAME_SUBTITLE = "Entrega no Setor 404"
TEAM = "Equipe: Eduardo, Mayk, Thomas"

# ---------- Fontes da HUD (tamanho em px) ----------
FONT_TITLE = 56
FONT_SUBTITLE = 28
FONT_SMALL = 20
FONT_HUD = 24
FONT_GAMEOVER = 64
FONT_WIN = 48

# ---------- Cores do texto da HUD (RGB 0-255) ----------
TEXT_TITLE = (0, 220, 255)
TEXT_WHITE = (255, 255, 255)
TEXT_TEAM = (200, 200, 200)
TEXT_PROMPT = (255, 220, 0)
TEXT_LIVES = (255, 100, 100)
TEXT_LOSE = (255, 60, 80)
TEXT_WIN = (60, 255, 140)
TEXT_LEVEL = (0, 230, 160)
TEXT_HINT = (150, 210, 255)
