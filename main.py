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

# ------------------------------------------------ necessary game settings ------------------------------------------------------

game_name = "Carrot Golf" # the name of the window that pops up
init_width = 1200 # pixels
init_height = 800 # pixels
FRAME = 0
FRAME_RATE = 60 # frames / second
background_color = (90, 50, 240) # rgb color; each value ranges from 0-225 inclusive

# ----------------------------------------------------- game logic --------------------------------------------------------------

# camera
cam = Camera(init_width, init_height, "configs/camera_configs/camera1.json")

# player
main_player = Donk("configs/donk_configs/donk1.json")

# ball
ball = Ball("configs/ball_configs/ball1.json")

# flag
flag = Flag("configs/flag_configs/flag1.json")

# tilemap
tilemap = None
with open('src/tilemaps/map3.json') as f:
    tilemap = TileMap(json.load(f))
    f.close()

def main_loop(FRAME):
    global cam

    # store old positions for collision resolution
    old_donk_pos = np.copy(main_player.pos)
    old_ball_pos = np.copy(ball.pos)

    # update each object
    main_player.update()
    ball.update()

    # handle collisions
    keep_donk_on_grass(main_player, tilemap, grass_id=1, old_pos=old_donk_pos)
    handle_ball_collisions(ball, tilemap, grass_id=1, wall_id=3, old_pos=old_ball_pos)

    # camera follows the players
    cam.pos = main_player.pos

    # apply a force on the ball from the hole
    if dist(flag.pos, ball.pos) < flag.force_radius * flag.scale:
        ball.accel = flag.force * (flag.pos - ball.pos) - (flag.friction * ball.vel)
    else:
        ball.accel = 0

    # spin the shoot angle to indicate how much time is left on the cooldown
    if main_player.action_cooldown > 0:
        main_player.shoot_angle += np.pi * 2 * (1 / (main_player.action_freq - 1))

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
    cam.render(screen, tilemap, [flag, ball, main_player])

"""
    It is up to the level to determine how ball collisions work. Given a donk
    who wants to hit a ball, check to see if the donk is allowed to hit the ball,
    and if so, ask the ball to resolve the collision.
"""
def handle_donk_hit_ball(donk, b):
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

def input_loop(keys, mouse, mouse_pos):
    global cam, tilemap

    # player shoot input
    if keys[pygame.K_LEFT] == True:
        main_player.shoot_angle -= main_player.angle_sensitivity
        if main_player.shoot_angle < 0:
            main_player.shoot_angle += np.pi * 2
    
    if keys[pygame.K_RIGHT] == True:
        main_player.shoot_angle += main_player.angle_sensitivity
        if main_player.shoot_angle > np.pi * 2:
            main_player.shoot_angle -= np.pi * 2
    
    if keys[pygame.K_UP] == True:
        main_player.power += main_player.angle_sensitivity
        if main_player.power > main_player.max_power:
            main_player.power = main_player.max_power
    
    if keys[pygame.K_DOWN] == True:
        main_player.power -= main_player.angle_sensitivity
        if main_player.power < main_player.min_power:
            main_player.power = main_player.min_power

    # player movement input
    if keys[pygame.K_a] == True:
        main_player.left = True
    else:
        main_player.left = False
    
    if keys[pygame.K_d] == True:
        main_player.right = True
    else:
        main_player.right = False
    
    if keys[pygame.K_w] == True:
        main_player.up = True
    else:
        main_player.up = False
    
    if keys[pygame.K_s] == True:
        main_player.down = True
    else:
        main_player.down = False

    # donk movement speed
    if keys[pygame.K_LSHIFT] == True:
        main_player.max_speed = main_player.init_max_speed
    if keys[pygame.K_LSHIFT] == False:
        main_player.max_speed = main_player.init_max_speed / 2

    # donk hit ball
    if keys[pygame.K_SPACE] == True:
        handle_donk_hit_ball(main_player, ball)

    # zoom in and out
    if keys[pygame.K_EQUALS] == True:
        cam.scale += 1
        if cam.scale > 3:
            cam.scale = 3
    if keys[pygame.K_MINUS] == True:
        cam.scale -= 1
        if cam.scale < 1:
            cam.scale = 1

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
        if event.type == pygame.VIDEORESIZE:
            # There's some code to add back window content here.
            cam.size = np.array([event.w, event.h])
            surface = pygame.display.set_mode((event.w, event.h),
                                              pygame.RESIZABLE)

pygame.quit()