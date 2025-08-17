from pygame import Rect

WIDTH = 960
HEIGHT = 540
TITLE = "Platformer"

# Estados do jogo
STATE_MENU = "menu"
STATE_PLAYING = "playing"
STATE_GAMEOVER = "gameover"
state = STATE_MENU

# Sons
sound_on = True
music_on = True

# Botões
BUTTON_W = 260
BUTTON_H = 56
BUTTON_SPACING = 16
menu_buttons = {
    "start": Rect(WIDTH // 2 - BUTTON_W // 2, 200, BUTTON_W, BUTTON_H),
    "toggle": Rect(WIDTH // 2 - BUTTON_W // 2, 200 + (BUTTON_H + BUTTON_SPACING), BUTTON_W, BUTTON_H),
    "exit": Rect(WIDTH // 2 - BUTTON_W // 2, 200 + 2 * (BUTTON_H + BUTTON_SPACING), BUTTON_W, BUTTON_H),
}

# Vars do Player
player_x = 100.0
player_y = 400.0
player_vx = 0.0
player_vy = 0.0
player_width = 32
player_height = 32
on_ground = False
player_facing_right = True

# Animações separadas
player_frame = 0      # para walk
player_timer = 0.0
player_idle_frame = 0 # para idle
idle_timer = 0.0      # timer do idle
blink_timer = 0.0

# Var de energia e choque com inimigo
player_health = 100
player_invincible = 0.0
player_knockback = 0.0

# Pulo duplo
jumps_left = 2 # Quantidade de pulos disponiveis (1 = pulo simples, 2 = pulo duplo, etc.)
jump_pressed_last_frame = False # Flag para evitar pulos múltiplos em uma única pressionada de tecla

# fundo
bg_x = 0
bg_y = 0
bg_speed_x = 100
bg_speed_y = 50

# teclas
keys_pressed = {"left": False, "right": False, "up": False}

# Inimigos
enemies = [
    # Inimigo 1: Patrulha sobre o chão principal
    {"x": 400.0, "y": HEIGHT - 24 - 32, "vx": 100.0, "left": 400.0, "right": 600.0, "frame": 0, "timer": 0.0, "state": "walk"},
    # Inimigo 2: Patrulha sobre o chão principal
    {"x": 700.0, "y": HEIGHT - 24 - 32, "vx": 120.0, "left": 600.0, "right": 850.0, "frame": 0, "timer": 0.0, "state": "walk"},
]

# Plataformas
platforms = [
    Rect(0, HEIGHT - 24, WIDTH, 24),     # Plataforma do chão principal
    Rect(200, HEIGHT - 150, 120, 24),    # Plataforma 1 flutuante
    Rect(500, HEIGHT - 250, 264, 24)     # Plataforma 2 flutuante
]

# Cor da borda
PLATFORM_BORDER_COLOR = (190, 113, 76)
# Cor do preenchimento da plataforma para garantir a visibilidade da borda
PLATFORM_FILL_COLOR = (120, 70, 50)

# Mouse tracking
mouse_pos = (0, 0)
dt = 0.0

# Tileset get
def get_tile(image_name, tile_x, tile_y, tile_w=32, tile_h=32):
    image = images.load(image_name)
    rect = Rect(tile_x * tile_w, tile_y * tile_h, tile_w, tile_h)
    return image.subsurface(rect)

# Uso do Mouse
def on_mouse_move(pos):
    global mouse_pos
    mouse_pos = pos

def on_mouse_down(pos):
    global state, sound_on, music_on
    if state != STATE_MENU:
        return
    for key, rect in menu_buttons.items():
        if rect.collidepoint(pos):
            if key == "start":
                go_play()
            elif key == "toggle":
                sound_on = not sound_on
                music_on = sound_on
                if music_on:
                    music.play("music.mp3")
                else:
                    music.stop()
            elif key == "exit":
                import sys
                sys.exit()

# Ver teclas
def on_key_down(key):
    global player_facing_right
    if key == keys.LEFT:
        keys_pressed["left"] = True
        player_facing_right = False
    elif key == keys.RIGHT:
        keys_pressed["right"] = True
        player_facing_right = True
    elif key == keys.UP or key == keys.SPACE:
        keys_pressed["up"] = True
    if key == keys.ESCAPE:
        go_menu()

def on_key_up(key):
    if key == keys.LEFT:
        keys_pressed["left"] = False
    elif key == keys.RIGHT:
        keys_pressed["right"] = False
    elif key == keys.UP or key == keys.SPACE:
        keys_pressed["up"] = False

# Lógica de Update
def update(delta_time):
    global dt, player_x, player_y, player_vx, player_vy, on_ground
    global player_frame, player_timer, player_idle_frame, idle_timer
    global player_invincible, player_knockback, player_health, blink_timer
    global jumps_left, jump_pressed_last_frame

    dt = delta_time
    if state != STATE_PLAYING:
        return

    # checagem de música
    if music_on and not music.is_playing("music.mp3"):
        music.play("music.mp3")

    # Timers e invencibilidade
    if player_invincible > 0.0:
        player_invincible -= dt
        blink_timer += dt
        if blink_timer > 0.1: 
            blink_timer = 0.0
        if player_invincible < 0.0:
            player_invincible = 0.0
            
    if player_knockback > 0.0:
        player_knockback -= dt
        if player_knockback < 0.0:
            player_knockback = 0.0

    # Reseta a contagem de pulos quando o jogador está no chão
    if on_ground:
        jumps_left = 2

    # Verifica se a tecla de pulo foi pressionada e se há pulos disponíveis
    can_jump_now = keys_pressed["up"] and not jump_pressed_last_frame
    if player_knockback <= 0.0 and can_jump_now and jumps_left > 0:
        player_vy = -400.0
        jumps_left -= 1
        on_ground = False
        if sound_on: sounds.jump.play()

    # Atualiza o estado da tecla de pulo para o próximo frame
    jump_pressed_last_frame = keys_pressed["up"]

    # Movimento Horizontal
    if player_knockback <= 0.0:
        player_vx = 0.0
        if keys_pressed["left"]:
            player_vx = -200.0
        if keys_pressed["right"]:
            player_vx = 200.0

    # Gravidade e Movimento
    player_vy += 1000.0 * dt
    player_x += player_vx * dt
    player_y += player_vy * dt

    # Colisão com as plataformas
    on_ground = False
    player_rect = Rect(player_x, player_y, player_width, player_height)
    for p in platforms:
        top_rect = Rect(p.x, p.y, p.width, 5)
        if player_rect.colliderect(top_rect) and player_vy >= 0:
            player_y = p.y - player_height
            player_vy = 0
            on_ground = True
            player_rect.y = player_y

    if player_y + player_height > HEIGHT - 24:
        player_y = HEIGHT - 24 - player_height
        player_vy = 0
        on_ground = True

    # Animação
    if on_ground:
        if player_vx == 0:
            # parado
            idle_timer += dt
            if idle_timer > 0.1:
                player_idle_frame = (player_idle_frame + 1) % 11
                idle_timer = 0.0
        else:
            # caminhando
            player_timer += dt
            if player_timer > 0.1:
                player_frame = (player_frame + 1) % 12
                player_timer = 0.0
            idle_timer = 0.0
    else:
        # pulando
        player_frame = 0 
        player_timer = 0.0
        idle_timer = 0.0

    # Inimigos
    player_rect = Rect(int(player_x), int(player_y), player_width, player_height)
    for e in enemies:
        e["x"] += e["vx"] * dt
        if e["x"] < e["left"] or e["x"] + 32 > e["right"]:
            e["vx"] *= -1
            
        e["timer"] += dt
        if e["timer"] > 0.1:
            if e["state"] == "walk":
                e["frame"] = (e["frame"] + 1) % 12
            else:
                e["frame"] = (e["frame"] + 1) % 11
            e["timer"] = 0.0
        
        enemy_rect = Rect(int(e["x"]), int(e["y"]), 32, 32)
        if player_rect.colliderect(enemy_rect) and player_invincible <= 0.0:
            player_health -= 20
            player_invincible = 0.5 
            blink_timer = 0.0 
            dx = player_x - e["x"]
            direction = 1.0 if dx >= 0 else -1.0
            player_vx = 300.0 * direction
            player_vy = -260.0
            player_knockback = 0.35
            if sound_on: sounds.hit.play()
            if player_health <= 0:
                go_menu()
                return

# Simplificado para usar um único tile, com borda
def draw_floating_platform(p, tile_size=24):
    # Desenha o retângulo da borda primeiro
    border_thickness = 2
    border_rect = Rect(p.x - border_thickness, p.y - border_thickness, p.width + border_thickness*2, p.height + border_thickness*2)
    screen.draw.filled_rect(border_rect, PLATFORM_BORDER_COLOR)

    # Desenha o preenchimento da plataforma dentro da borda
    platform_rect = Rect(p.x, p.y, p.width, p.height)
    screen.draw.filled_rect(platform_rect, PLATFORM_FILL_COLOR)

    # Depois desenha os tiles da plataforma por cima
    num_tiles_x = p.width // tile_size
    num_tiles_y = p.height // tile_size

    for y in range(num_tiles_y):
        for x in range(num_tiles_x):
            screen.blit(images.tile_0020, (p.x + x * tile_size, p.y + y * tile_size))

# Elementos
def draw():
    if state == STATE_MENU:
        draw_background(dt)
        draw_menu()
    elif state == STATE_PLAYING or state == STATE_GAMEOVER:
        draw_background(dt)

        # Terreno
        for i, p in enumerate(platforms):
            tile_size = 24
            
            # Usa o ground tileset para a plataforma principal (primeira na lista)
            if i == 0:
                ground_tile = images.ground_tileset
                num_tiles_x = p.width // tile_size
                num_tiles_y = p.height // tile_size
                for y in range(num_tiles_y):
                    for x in range(num_tiles_x):
                        screen.blit(ground_tile, (p.x + x * tile_size, p.y + y * tile_size))
            
            # Usa a nova função para todas as outras plataformas
            else:
                draw_floating_platform(p)
                        
        # Jogador
        sprite = None
        # Seleciona o sprite sheet correto com base na direção do jogador
        if player_facing_right:
            if on_ground:
                if player_vx == 0:
                    sprite = get_tile("player_idle", player_idle_frame, 0, 32, 32)
                else:
                    sprite = get_tile("player_walk", player_frame, 0, 32, 32)
            else:
                sprite = get_tile("player_jump", 0, 0, 32, 32)
        else: # Virado para a esquerda
            if on_ground:
                if player_vx == 0:
                    sprite = get_tile("player_idle_flip", player_idle_frame, 0, 32, 32)
                else:
                    sprite = get_tile("player_walk_flip", player_frame, 0, 32, 32)
            else:
                sprite = get_tile("player_jump_flip", 0, 0, 32, 32)

        # jogador invencível
        if sprite:
            temp_sprite = sprite.copy()
            screen.blit(temp_sprite, (int(player_x), int(player_y)))
            
        # inimigos
        for e in enemies:
            enemy_sprite = None
            # Seleciona o sprite sheet do inimigo com base na direção
            if e["vx"] >= 0: # Para a direita
                enemy_sprite = get_tile("enemy_walk" if e["state"] == "walk" else "enemy_idle", e["frame"], 0, 32, 32)
            else: # Para a esquerda
                enemy_sprite = get_tile("enemy_walk_flip" if e["state"] == "walk" else "enemy_idle_flip", e["frame"], 0, 32, 32)
            
            screen.blit(enemy_sprite, (int(e["x"]), int(e["y"])))

        # barra
        border_thickness = 2
        hp_bar_x, hp_bar_y, hp_bar_width, hp_bar_height = 20, 18, 200, 18
        
        # Desenha a borda da barra de saúde
        border_rect = Rect(hp_bar_x - border_thickness, hp_bar_y - border_thickness, hp_bar_width + border_thickness*2, hp_bar_height + border_thickness*2)
        screen.draw.filled_rect(border_rect, (150, 40, 40))

        # Desenha a barra de saúde interna (fundo e preenchimento)
        screen.draw.filled_rect(Rect(hp_bar_x, hp_bar_y, hp_bar_width, hp_bar_height), (60, 60, 60))
        hp_width = max(0, min(hp_bar_width, int(hp_bar_width * (player_health / 100.0))))
        screen.draw.filled_rect(Rect(hp_bar_x, hp_bar_y, hp_width, hp_bar_height), (200, 50, 50))


# Background Animado
def draw_background(dt):
    global bg_x, bg_y
    bg_x -= bg_speed_x * dt
    bg_y -= bg_speed_y * dt
    tile_width = images.bg_tile.get_width()
    tile_height = images.bg_tile.get_height()
    tiles_x = (WIDTH // tile_width) + 2
    tiles_y = (HEIGHT // tile_height) + 2
    for i in range(tiles_x):
        for j in range(tiles_y):
            x_pos = bg_x + i * tile_width
            y_pos = bg_y + j * tile_height
            screen.blit("bg_tile", (x_pos, y_pos))
    if bg_x <= -tile_width:
        bg_x += tile_width
    if bg_y <= -tile_height:
        bg_y += tile_height

# Menu
def draw_menu():
    for key, rect in menu_buttons.items():
        hovered = rect.collidepoint(mouse_pos)
        screen.draw.filled_rect(Rect(rect.x, rect.y, rect.width, rect.height),
                                 (60, 90, 120, 150) if hovered else (40, 60, 90, 150)) 
    screen.draw.text("Iniciar", center=menu_buttons["start"].center, fontsize=28, color="white")
    label = "Sons: ON" if sound_on else "Sons: OFF"
    screen.draw.text(label, center=menu_buttons["toggle"].center, fontsize=28, color="white")
    screen.draw.text("Sair do Jogo", center=menu_buttons["exit"].center, fontsize=28, color="white")

# Estados
def go_play():
    global state, player_x, player_y, player_vx, player_vy, on_ground, player_health, player_invincible, player_knockback, jumps_left
    player_x = 100.0
    player_y = HEIGHT - 24 - player_height
    player_vx = 0.0
    player_vy = 0.0
    on_ground = False
    player_health = 100
    player_invincible = 0.0
    player_knockback = 0.0
    jumps_left = 2 # Garante que o jogador começa com dois pulos
    enemies[0]["x"], enemies[0]["y"], enemies[0]["vx"] = 400.0, HEIGHT - 24 - 32, 100.0
    enemies[1]["x"], enemies[1]["y"], enemies[1]["vx"] = 700.0, HEIGHT - 24 - 32, 120.0
    state = STATE_PLAYING
    if music_on:
        music.play("music.mp3")

def go_menu():
    global state
    state = STATE_MENU
    if music_on:
        music.play("music.mp3")

def go_gameover():
    global state
    state = STATE_GAMEOVER
    music.stop()

music.play("music.mp3")
