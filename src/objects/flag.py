from src.objects.sprite import Sprite
import pygame
import numpy as np
import json

class Flag(Sprite):
    def __init__(self, conf):
        self.config = None
        with open(conf) as f:
            self.config = json.load(f)
            f.close()

        super().__init__(self.config["init_pos"][0], self.config["init_pos"][1], self.config["init_size"][0], self.config["init_size"][1], self.config["image_path"])
        self.scale = self.config["init_scale"]
        self.force = self.config["force"] # the force with which it attracts the ball
        self.friction = self.config["friction"] # the force of friction of the ball when it is in the hole. this term will be multiplied by the ball's velocity
        self.force_radius = self.config["force_radius"] # the distance the flag force will start attracting the ball
        self.hole_location = self.config["hole_location"] # the location of the center of the hole in the source image. expressed as [x,y] where x,y are between 0 and 1
        self.max_ball_speed_for_score = self.config["max_ball_speed_for_score"] # if a ball has more than this speed, it can not be scored by the flag
        self.min_ball_dist_for_score = self.config["min_ball_dist_for_score"] # if a ball is further away than this distance, it cannot be scored

        self.players = ... # each flag should have a list of players associated with it. this would be optionally used for specific game modes

    def render(self, screen, cam):
        sprite_image = self.get_image()
        img = pygame.transform.scale_by(sprite_image, cam.scale * self.scale)
        new_position = (self.pos * cam.scale) - (cam.pos * cam.scale - cam.size * 0.5) - (self.size * self.scale * cam.scale * np.array(self.hole_location))
        screen.blit(img, new_position)