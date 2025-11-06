import pygame, random, math

ball_mod = 30
p_mod = 25
p_size = (20, 150)
ball_size = (25, 25)
p1_pos = p2_pos = ball_pos = (0, 0)
ball_mov = (0, 0)
p1_score = p2_score = 0
ball_spd = 0.0

def get_random_mov():
    r = 0
    while abs(r) < 0.5:
        r = random.random() - random.random()
    return r

def setup():
    global screen, clock, running

    pygame.init()
    screen = pygame.display.set_mode((1600, 900))
    clock = pygame.time.Clock()
    running = True

def reset():
    global p1_pos, p2_pos, ball_pos, ball_mov, p1_score, p2_score

    p1_pos = (30, 10)
    p2_pos = (1550, 10)
    ball_pos = (800, 450)

    ball_mov = (get_random_mov(), get_random_mov())
    p1_score = p2_score = 0
    ball_spd = 0.0

def step(p1_mov, p2_mov):
    global screen, clock, running, p1_pos, p2_pos, p_mod, ball_pos, ball_mod, ball_mov, p1_score, p2_score

    if not running:
        quit_game()
        exit(0)

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

    screen.fill('black')

    # Game Render Here
    r1 = 0
    r2 = 0

    r1 += reward_distance(p1_pos, (0, p1_mov))
    r2 += reward_distance(p2_pos, (0, p2_mov))

    p1_pos = move_entity(p1_pos, p_mod, (0, p1_mov))
    p2_pos = move_entity(p2_pos, p_mod, (0, p2_mov))
    ball_pos = move_entity(ball_pos, ball_mod, ball_mov)

    is_game_over = False
    point, hb_r1, hb_r2 = hitbox_borders()
    if point != 0:
        is_game_over = True
    hp_r1, hp_r2 = hitbox_players()

    r1 += hp_r1
    r2 += hp_r2
    r1 += hb_r1
    r2 += hb_r2

    p1_score += r1
    p2_score += r2

    render()

    pygame.display.flip()
    clock.tick(60)

    return r1, r2, get_p1_state(), get_p2_state(), is_game_over

def move_entity(e_pos, e_mod, e_mov):
    e_mov = (e_mov[0] * e_mod, e_mov[1] * e_mod)
    e_pos = (e_pos[0] + e_mov[0], e_pos[1] + e_mov[1])
    return e_pos

def calculate_distance(p_i, p_f):
    x_i, y_i = p_i
    x_f, y_f = p_f

    return math.sqrt(pow(x_f - x_i, 2) + pow(y_f - y_i, 2))

def reward_distance(p_pos, p_mov):
    global p_mod, ball_pos

    p_new_pos = move_entity(p_pos, p_mod, p_mov)

    d_pos = calculate_distance(p_pos, ball_pos)
    d_new = calculate_distance(p_new_pos, ball_pos)

    if d_new < d_pos:
        return 0.1
    elif d_new > d_pos:
        return -0.1
    return 0.0

def update_ball_spd():
    global ball_mov, ball_pos, ball_mod, ball_spd

    next_pos = move_entity(ball_pos, ball_mod, ball_mov)
    ball_spd = calculate_distance(ball_pos, next_pos)

def hitbox_borders():
    global screen, ball_pos, ball_mov, ball_size
    
    point = 0
    r1 = r2 = 0

    x_pos, y_pos = ball_pos
    x_mov, y_mov = ball_mov
    x_size, y_size = ball_size
    if y_pos < 0:
        y_pos = 0
        y_mov = -y_mov
    elif y_pos + y_size >= screen.get_height():
        y_pos = screen.get_height() - 1 - y_size
        y_mov = -y_mov
    
    if x_pos < 0:
        x_pos = 0
        point = 2
        r2 = 0.5
        r1 = -1.0
    elif x_pos + x_size >= screen.get_width():
        x_pos = screen.get_width() - 1
        point = 1
        r2 = -1.0
        r1 = 0.5
    
    ball_pos = (x_pos, y_pos)
    ball_mov = (x_mov, y_mov)

    return point, r1, r2

def hitbox_players():
    global screen, p_size, ball_pos, ball_size, ball_mov, p1_pos, p2_pos

    p1_x_min, p1_y_min = p1_pos
    p1_x_max, p1_y_max = (p1_x_min + p_size[0], p1_y_min + p_size[1])

    p2_x_min, p2_y_min = p2_pos
    p2_x_max, p2_y_max = (p2_x_min + p_size[0], p2_y_min + p_size[1])

    b_x_min, b_y_min = ball_pos
    b_x_max, b_y_max = (b_x_min + ball_size[0], b_y_min + ball_size[1])

    r1 = r2 = 0

    if b_x_min <= p1_x_max and b_y_min >= p1_y_min and b_y_max <= p1_y_max:
        ball_mov = (random.random(), get_random_mov())
        r1 = 1
    if b_x_max >= p2_x_min and b_y_min >= p2_y_min and b_y_max <= p2_y_max:
        ball_mov = (-random.random(), get_random_mov())
        r2 = 1

    if p1_y_min < 0:
        p1_y_min = 0
    elif p1_y_max >= screen.get_height():
        p1_y_min = screen.get_height() - 1 - p_size[1]

    if p2_y_min < 0:
        p2_y_min = 0
    elif p2_y_max >= screen.get_height():
        p2_y_min = screen.get_height() - 1 - p_size[1]

    p1_pos = (p1_x_min, p1_y_min)
    p2_pos = (p2_x_min, p2_y_min)

    return r1, r2

def render():
    global screen, p1_pos, p2_pos, p_size, ball_pos, ball_size

    pygame.draw.rect(screen, 'white', pygame.Rect(p1_pos, p_size))
    pygame.draw.rect(screen, 'white', pygame.Rect(p2_pos, p_size))
    pygame.draw.rect(screen, 'white', pygame.Rect(ball_pos, ball_size))

def get_p1_state():
    return [p1_pos[1], ball_pos[0], ball_pos[1], ball_mov[0], ball_mov[1], ball_spd]

def get_p2_state():
    return [p2_pos[1], ball_pos[0], ball_pos[1], ball_mov[0], ball_mov[1], ball_spd]

def quit_game():
    pygame.quit()