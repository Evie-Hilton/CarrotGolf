import pygame
import json
from src.objects.camera import Camera
from src.objects.tilemap import TileMap
from src.objects.donk import Donk
from src.objects.ball import Ball
from src.objects.flag import Flag
import numpy as np
from pygame import Rect
pygame.init()
pygame.joystick.init()

# ------------------------------------------------ necessary game settings ------------------------------------------------------

game_name = "Carrot Golf" # the name of the window that pops up
init_width = 1200 # pixels
init_height = 800 # pixels
FRAME = 0
FRAME_RATE = 60 # frames / second
background_color = (90, 50, 240) # rgb color; each value ranges from 0-225 inclusive

# ----------------------------------------------------- game logic --------------------------------------------------------------

# if someone is using the keyboard to play, set this to true
keyboard_player = False

# level config
with open('configs/level_configs/debug_level3.json') as f:
    level_config = json.load(f)

# tilemap
tilemap = None
with open(level_config["map"]) as f:
    tilemap = TileMap(json.load(f))
    f.close()

# camera
cam = Camera(init_width, init_height, level_config["camera"])

# a player is defined by its input device. 
players = {}
if keyboard_player:
    players["keyboard"] = {"donk": Donk(level_config["new_donk"]), "type": "keyboard"}

# ball
balls = []
if tilemap.map_name == "debugmap1":
    d = 0
    for i in range(10):
        for c in range(4):
            r = np.random.randint(1, 3)
            balls.append(Ball(f"configs/ball_configs/ball{r}.json"))
            balls[d].pos[0] += 10 * i
            balls[d].pos[1] += 10 * c
            d += 1
else:
    balls.append(Ball(level_config["ball"]))

# flag
flags = []
if tilemap.map_name == "debugmap1":
    for i in range(20):
        flags.append(Flag(level_config["flag"]))
        flags[i].pos[0] -= i * 15 - 55
        flags[i].pos[1] += 100
else:
    flags.append(Flag(level_config["flag"]))

def main_loop(FRAME):
    global cam

    # handle donks wanting to hit the balls

    for key in players:
        if players[key]["donk"].action:
            for b in balls:
                handle_donk_hit_ball(players[key]["donk"], b)

    # store old positions for collision resolution
    old_donk_positions = []
    old_ball_positions = []
    for key in players:
        old_donk_positions.append(np.copy(players[key]["donk"].pos))
    for b in balls:
        old_ball_positions.append(np.copy(b.pos))

    # update each object
    for key in players:
        players[key]["donk"].update()
    for b in balls:
        b.update()

    # handle collisions - this might become mad because a dictionary is unordered and were using the loop order to index an array from before
    for i, key in enumerate(players):
        keep_donk_on_grass(players[key]["donk"], tilemap, grass_id=1, old_pos=old_donk_positions[i])
    for i, b in enumerate(balls):
        handle_ball_collisions(b, tilemap, grass_id=1, wall_id=3, old_pos=old_ball_positions[i])

    # camera follows the center of mass of all players
    com = np.array([0.0, 0.0])
    for key in players:
        com += players[key]["donk"].pos
    if len(players) > 0:
        com /= len(players)
    cam.pos = com

    # reset the acceleration of each ball. then check each ball against each flag and compute forces
    for b in balls:
        b.accel = np.array([0, 0], dtype=np.float32)
    for f in flags:
        # for each ball, we check it against each flag
        for b in balls:
            # if the ball is close enough to the hole and is moving slow enough, then the ball gets scored
            if dist(f.pos, b.pos) < f.min_ball_dist_for_score and np.linalg.norm(b.vel) < f.max_ball_speed_for_score:
                balls.remove(b)
            # apply a force on the ball from the hole
            elif dist(f.pos, b.pos) < f.force_radius * f.scale:
                b.accel += f.force * (f.pos - b.pos) - (f.friction * b.vel)

    # spin the shoot angle to indicate how much time is left on the cooldown
    for key in players:
        if players[key]["donk"].action_cooldown > 0:
            players[key]["donk"].shoot_angle += np.pi * 2 * (1 / (players[key]["donk"].action_freq - 1))

def dist(p=(0, 0), p2=(0, 0)):
    return np.sqrt((p[0] - p2[0])**2+(p[1] - p2[1])**2)

def handle_ball_collisions(ball, map, grass_id, wall_id, old_pos):
    """
        given a ball, collide it with the walls, and also sink it into the water if necessary.
        This function assumes the water id is any tile with an id other than grass or wall
    """
    # if the ball is touching a wall, handle that collision
    new_pos = np.copy(ball.pos)
    if wall_id in get_tiles_touching(ball, map)[-1]:
        # move the ball in the x direction
        ball.pos[1] = old_pos[1]
        if wall_id in get_tiles_touching(ball, map)[-1]: # if a collision still happens, then collide in the x direction
            ball.pos[0] = old_pos[0]
            ball.vel[0] *= -1
        # move the ball in the y direction
        ball.pos[1] = new_pos[1]
        if wall_id in get_tiles_touching(ball, map)[-1]: # if a collision still happens, then collide in the y direction
            ball.pos[1] = old_pos[1]
            ball.vel[1] *= -1
    elif not grass_id in get_tiles_touching(ball, map)[-1]: # if the ball isn't touching a wall, then if it also isn't touching grass, then sink it
        ball.pos = ball.last_hit_pos
        ball.vel = np.array([0, 0], dtype=np.float32)
        ball.accel = np.array([0, 0], dtype=np.float32)

def keep_donk_on_grass(donk, map, grass_id, old_pos):
    """
        given a donk with a new position, and the position of the donk in the previous frame,
        this function ensures that the donk remains on tiles with id=grass_id
    """
    new_pos = np.copy(donk.pos)
    # move the player in the x direction and check for a collision
    donk.pos[1] = old_pos[1]
    if not bottom_is_only_touching(donk, map, grass_id):
        # revert back the x position
        donk.pos[0] = old_pos[0]
    # move the player in the y direction and check for a collision
    donk.pos[1] = new_pos[1]
    if not bottom_is_only_touching(donk, map, grass_id):
        # revert back the y position
        donk.pos[1] = old_pos[1]

def bottom_is_only_touching(sprite, map, tile_id):
    """
        checks if all of the bottom most tiles that the sprite is touching is tile_id
    """
    return all(tile_id == np.array(get_tiles_touching(sprite, map)[-1]))

def get_tiles_touching(sprite, map):
    """
        given a sprite and the current tilemap, return a list of all tile ids that that sprite is touching
    """
    # get the top left most tile
    lefttop = map.get_tile_from_point(sprite.pos - (sprite.size * 0.5 * sprite.scale))
    # get the bottom right most tile
    rightbottom = map.get_tile_from_point(sprite.pos + (sprite.size * 0.5 * sprite.scale))

    # get the id of each tile the sprite is touching..... 
    tiles = []
    r = 0
    for y in range(lefttop[1], rightbottom[1] + 1):
        tiles.append([])
        for x in range(lefttop[0], rightbottom[0] + 1):
            if x >= 0 and x < map.size[0] and y >= 0 and y < map.size[1]:
                tiles[r].append(map.map[y][x])
        r += 1
    return tiles

def paint_loop(screen):
    # normally this function does a lot, but since the camera moves, it's up
    # to the camera to render the scene
    pdonks = []
    for key in players:
        pdonks.append(players[key]["donk"])
    cam.render(screen, tilemap, flags + balls + pdonks)

"""
    It is up to the level to determine how ball collisions work. Given a donk
    who wants to hit a ball, check to see if the donk is allowed to hit the ball,
    and if so, ask the ball to resolve the collision.
"""
def handle_donk_hit_ball(donk, b):
    # only allow a donk to hit a ball if the ball is not moving
    if np.linalg.norm(b.vel) >= level_config["epsilon"]:
        return
    # get the ball rectangle
    b_size = b.size * b.scale
    b_pos = b.pos - (b.size * 0.5 * b.scale)
    ball_rectangle = Rect(float(b_pos[0]), float(b_pos[1]), float(b_size[0]), float(b_size[1]))

    # get the donk rectangle
    d_size = donk.size * donk.scale
    d_pos = donk.pos - (donk.size * 0.5 * donk.scale)
    donk_rectangle = Rect(float(d_pos[0]), float(d_pos[1]), float(d_size[0]), float(d_size[1]))

    # check if the are intersecting, and if so, do the collision
    if ball_rectangle.colliderect(donk_rectangle) and donk.action_cooldown == 0:
        donk.action_cooldown = donk.action_freq
        b.hit_ball(donk)

def get_stick(joy, x_axis, y_axis, deadzone=0.15):
    v = np.array([joy.get_axis(x_axis), joy.get_axis(y_axis)])
    mag = np.linalg.norm(v)
    if mag < deadzone:
        return np.zeros(2)
    # rescale so output ramps smoothly from 0 at the deadzone edge to 1 at full tilt
    scaled = (mag - deadzone) / (1 - deadzone)
    return v / mag * min(scaled, 1.0)

def input_loop(keys, mouse, mouse_pos):
    global cam, tilemap
    for key in players:
        if players[key]["type"] == "keyboard":
            keyp = players[key]["donk"]
            # player shoot input
            if keys[pygame.K_LEFT] == True:
                keyp.shoot_left = True
            else:
                keyp.shoot_left = False
            if keys[pygame.K_RIGHT] == True:
                keyp.shoot_right = True
            else:
                keyp.shoot_right = False
            if keys[pygame.K_UP] == True:
                keyp.shoot_up = True
            else:
                keyp.shoot_up = False
            if keys[pygame.K_DOWN] == True:
                keyp.shoot_down = True
            else:
                keyp.shoot_down = False

            # player movement input
            if keys[pygame.K_a] == True:
                keyp.left = True
            else:
                keyp.left = False
            
            if keys[pygame.K_d] == True:
                keyp.right = True
            else:
                keyp.right = False
            
            if keys[pygame.K_w] == True:
                keyp.up = True
            else:
                keyp.up = False
            
            if keys[pygame.K_s] == True:
                keyp.down = True
            else:
                keyp.down = False

            # donk movement speed
            if keys[pygame.K_LSHIFT] == True:
                keyp.sprinting = True
            else:
                keyp.sprinting = False

            # donk hit ball
            if keys[pygame.K_SPACE] == True:
                keyp.action = True
            else:
                keyp.action = False
        elif players[key]["type"] == "controller":
            players[key]["donk"].motion       = get_stick(joy, 0, 1)
            players[key]["donk"].shoot_vector = get_stick(joy, 2, 3) * np.array([1,-1])
            players[key]["donk"].shoot_power  = joy.get_axis(4) + 1.0 / 2.0 # renormalize to [0,1) becuase why is it in (-1, 1)???
            players[key]["donk"].action       = joy.get_axis(5) > 0


    # zoom in and out
    # i designed the zoom function so that the scale only works for integers. then for shits and giggles
    # i tried using floats and it still works exactly how you expect it would and i have no idea
    # why but it's pretty lit
    if keys[pygame.K_EQUALS] == True:
        cam.scale += 0.1
        if cam.scale > 3:
            cam.scale = 3
    if keys[pygame.K_MINUS] == True:
        cam.scale -= 0.1
        if cam.scale < 0.5:
            cam.scale = 0.5

# -------------------------------------------------- background functionality -------------------------------------------------

# below makes the code function. It is not necessary to fully understand how it works
screen = pygame.display.set_mode(cam.size, pygame.RESIZABLE | pygame.SCALED, vsync=1)
pygame.display.set_caption(game_name)
clock = pygame.time.Clock()
run = True

while run:
    # fill the background with the background color
    screen.fill(background_color)

    main_loop(FRAME) # the current frame is passed to the main loop if you so choose to use it
    paint_loop(screen) # screen gets passed so that the print_loop function can draw on the screen
    input_loop(pygame.key.get_pressed(), pygame.mouse.get_pressed(), pygame.mouse.get_pos()) # a list of all inputs
    # the mouse_pressed input is a tuple containing: (left_click, middle_click, right_click)

    # increment the frame number. This is to keep track of what frame the game is on
    FRAME += 1
    clock.tick(FRAME_RATE) # keeps the game running at a max speed of 'FRAME_RATE' frames/second (might be slower if computations are heavy)
    # this makes sure everything is closed properly when the window is closed
    pygame.display.flip()
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            run = False
        elif event.type == pygame.VIDEORESIZE:
            # There's some code to add back window content here.
            cam.size = np.array([event.w, event.h])
            surface = pygame.display.set_mode((event.w, event.h),
                                              pygame.RESIZABLE)
        elif event.type == pygame.JOYDEVICEADDED: # joystick added (called on the first frame if controller already plugged in)
            joy = pygame.joystick.Joystick(event.device_index)
            players[joy.get_instance_id()] = {"donk": Donk(level_config["new_donk"]), "joy": joy, "type": "controller"}
            players[joy.get_instance_id()]["donk"].input_type = "controller"
            print("Connected:", joy.get_name())
        elif event.type == pygame.JOYDEVICEREMOVED:
            players.pop(event.instance_id, None)
            print("Disconnected: ", event.instance_id)

pygame.quit()