# Cyber Delivery: Entrega no Setor 404 (PyOpenGL)

Jogo 2D de rolagem lateral: um drone coleta pacotes de dados e desvia de obstáculos cibernéticos.

**Equipe:** Eduardo, Mayk, Thomas

## Instalação e execução
```
pip install PyOpenGL glfw numpy pillow pygame
python main.py
```
Requer OpenGL 3.3+. `pygame` é opcional e usada **só para os efeitos sonoros** (`pygame.mixer`); sem ela o jogo roda em silêncio. No Windows o áudio usa o driver DirectSound automaticamente (o padrão abre o dispositivo muito devagar nesta máquina). (Opcional: `python make_assets.py` regenera as imagens de `assets/`.)

## Controles
- **ESPAÇO**: iniciar · **W/S ou ↑/↓**: mover o drone · **R**: reiniciar (Game Over/Vitória) · **ESC**: sair

## Regras
Comece com 3 vidas. Pacotes dão +50 pontos; sobreviver dá 10 pontos por segundo. Bater num obstáculo tira 1 vida (com 1,5 s de invulnerabilidade). **Vitória:** 1000 pontos. **Derrota:** 0 vidas.

---

## Ajustes rápidos — `config.py`

Todos os parâmetros do jogo ficam em **[`config.py`](config.py)**. Mude um valor lá e rode `python main.py`; nenhum outro arquivo precisa ser tocado. É daqui que saem as modificações pedidas na arguição (Momento 3):

| Quero mudar... | Constante em `config.py` | Exemplo |
|---|---|---|
| Velocidade do drone | `DRONE_SPEED` | `350` → `600` (mais rápido) |
| Tamanho do drone | `DRONE_WIDTH`, `DRONE_HEIGHT` | dobrar para o drone maior |
| Inclinação do drone ao mover | `DRONE_TILT_MAX` | `15` → `45` (inclina mais) |
| Velocidade da animação do propulsor | `DRONE_ANIM_FPS` | `12` → `24` |
| Velocidade dos obstáculos | `OBSTACLE_SPEED_MIN/MAX` | aumentar os dois |
| Rotação do obstáculo | `OBSTACLE_SPIN` | `60` → `180` graus/s |
| Rotação do pacote | `PACKET_SPIN` | `120` → `0` (para de girar) |
| "Pulso" (escala) do pacote | `PACKET_PULSE_AMP` | `0.2` → `0.6` (pulsa mais) |
| Quão rápido o jogo fica difícil | `DIFFICULTY_RAMP_SECONDS` | menor = mais difícil mais cedo |
| Pontuação para vencer | `WIN_SCORE` | `1000` → `300` (partida curta) |
| Vidas iniciais | `START_LIVES` | `3` → `1` |
| Cor de fundo | `COLOR_BG` | `(0.02,0.02,0.08,1)` RGBA 0–1 |
| Cores do texto da HUD | `TEXT_*` | RGB 0–255 |
| Velocidades do parallax | `PARALLAX_LAYERS` | 3º número de cada camada |
| Faíscas/explosão | `COLLECT_BURST`, `EXPLOSION_BURST`, `*_COLOR` | quantidade e cor |
| Volume do som | `MASTER_VOLUME` | `0.5` → `0.0` (mudo) a `1.0` |
| Ligar/desligar som | `SOUND_ON` | `True`/`False` |
| Tamanho das fontes da HUD | `FONT_TITLE`, `FONT_HUD`, ... | px de cada texto |
| Piscada do dano | `DRONE_DAMAGE_BLINK_RATE` | piscadas/s ao bater |
| Onde os objetos surgem/somem | `SPAWN_X_MARGIN`, `DESPAWN_X` | bordas da tela |

> Princípio: `config.py` concentra os parâmetros de **jogabilidade e estilo** (tamanhos, cores). As **posições** do texto (layout) ficam nas funções `_menu_screen`/`_score_bar`/`_end_screen` de `game.py`, e os literais que **desenham** a arte/som vivem nos geradores de `texture.py`/`audio.py`, pois são dados, não ajustes.

Para alterar uma **propriedade visual pelo shader** (ex.: deixar tudo mais claro), edite `shaders/fragment.frag` — a linha `rgb = c.rgb * uTint.rgb + c.rgb * uGlow` controla cor base e brilho.

---

## Estrutura
| Arquivo | Conteúdo |
|---|---|
| `main.py` | Janela GLFW, contexto OpenGL 3.3 core, laço principal com Delta Time |
| `config.py` | **Todos os parâmetros ajustáveis** (velocidades, tamanhos, cores, regras) |
| `game.py` | Máquina de estados (Menu, Jogando, Game Over, Vitória), spawn, colisões |
| `controls.py` | Entrada do usuário (teclado) |
| `game_object.py` | Entidade com VAO/VBO próprios, matrizes Model/Ortho, colisão AABB |
| `hud.py` | Renderização de texto na tela (cache de texturas de string) |
| `particles.py` | Sistema de partículas (faíscas, explosão, rastro do propulsor) |
| `audio.py` | Efeitos sonoros sintetizados por código (coleta, dano, vitória, derrota) |
| `shader.py` | Carrega/compila/liga os shaders e define uniforms |
| `shaders/vertex.vert`, `shaders/fragment.frag` | Código GLSL |
| `texture.py` | Criação de texturas OpenGL + geradores procedurais das imagens |
| `make_assets.py` | Gera os PNG de `assets/` a partir de `texture.py` |
| `assets/*.png` | Texturas usadas no jogo |

## Desafios gráficos adicionais
O trabalho exige **pelo menos um** recurso extra; aqui há três:

1. **Efeito parallax** (`config.PARALLAX_LAYERS`, `game.py::_scroll_parallax`): 3 camadas de fundo (nebulosa 25 px/s, estrelas 80 px/s, grade 220 px/s). Cada camada é um quad de tela cheia com textura `GL_REPEAT`; a cada frame o `uv_offset` avança conforme a velocidade da camada e o vertex shader soma esse deslocamento às coordenadas de textura. Camadas mais próximas rolam mais rápido → profundidade.
2. **Animação por spritesheet** (`assets/drone.png`, `game.py::_animate_drone`): o drone é uma tira de 4 quadros (384×48). `uv_scale = (1/4, 1)` amostra um quadro e `uv_offset.x = quadro/4` escolhe qual, animando o propulsor no tempo.
3. **Sistema de partículas** (`particles.py`): faíscas ao coletar, explosão ao colidir e rastro do propulsor. Todas reutilizam um único quad e usam **blending aditivo** (`GL_ONE`) para o efeito de brilho.

---

## Onde está cada requisito
| Req. | Local |
|---|---|
| R01 Primitivas/vértices | `game_object.py` → `QUAD` (2 triângulos, `GL_TRIANGLES`) |
| R02 VAO/VBO | `game_object.py` → `_init_gl()` |
| R03 Shaders | `shaders/*.vert/.frag`, `shader.py`; tint/glow ao sofrer dano em `game.py::_update_invuln` |
| R04 Transformações | `game_object.py::model_matrix`; inclinação do drone, rotação e pulso dos pacotes em `game.py::_update_entities` |
| R05 Projeção ortográfica | `game_object.py::ortho` (0–800 × 0–600) |
| R06 Texturas | `texture.py::Texture`, carregadas de `assets/` em `game.py::__init__` |
| R07 Animação | Spritesheet do drone, camadas de fundo (`uv_offset`), pacotes girando/pulsando, partículas |
| R08 Tela inicial | `game.py::_render_hud` (estado `MENU`), textos em `config.py` |
| R09 Controle | `controls.py` |
| R10 Comportamentos | `game.py::_update_player`, `_spawn_obstacle`, `_spawn_packet` |
| R11 Colisão AABB | `game_object.py::collides` · `game.py::_collisions` |
| R12 Pontuação e vidas | `game.py::score`, HUD em `_render_hud` |
| R13 Fim de jogo | `game.py::_check_end` (0 vidas → Game Over; 1000 pontos → Vitória) |
| R14 Reinício | `game.py::reset` |
| R15 Modularização | arquivos da tabela "Estrutura" |
| R16 Documentação | este README |
| R17 Identificação | marcadores `# R0x` e `# [OpenGL]` no código |

## Guia da defesa (Momento 2 — demonstração técnica)
- **VBO/VAO:** `game_object.py::_init_gl` (`glGenVertexArrays`, `glGenBuffers`, `glVertexAttribPointer`).
- **Shaders:** `shader.py` compila/linka; `shaders/vertex.vert` faz `MVP` e repassa UV; `shaders/fragment.frag` amostra textura e aplica `uTint`/`uGlow`.
- **Transformações:** `game_object.py::model_matrix` (T·R·S) — para "mudar a escala/rotação ao vivo", use `DRONE_*`/`*_SPIN`/`PACKET_PULSE_AMP` em `config.py`.
- **Texturas:** `texture.py::Texture.from_file` (`glTexImage2D`, filtros, `GL_REPEAT`).
- **Objeto animado:** `game.py::_animate_drone` (spritesheet) e `_scroll_parallax` (fundo).
- **Recurso adicional:** parallax, spritesheet e partículas (seção acima).

## Créditos e licenças
Todas as imagens de `assets/` são geradas por código (`texture.py`/`make_assets.py`) e todos os efeitos sonoros são sintetizados por código (`audio.py`); nenhum recurso externo é usado. Texto da HUD rasterizado com a fonte DejaVu Sans (ou Arial, se disponível) via Pillow. Áudio tocado por `pygame.mixer` (apenas reprodução — toda a renderização é OpenGL + GLFW). Para trocar por arte ou som de terceiros, mantenha o nome do arquivo e cite a fonte e a licença aqui.
