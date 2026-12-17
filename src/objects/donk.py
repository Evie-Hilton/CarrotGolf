from src.objects.sprite import Sprite
import numpy as np
import json
import pygame
import math

class Donk(Sprite):
    def __init__(self, conf, id=0):
        self.config = None
        with open(conf) as f:
            self.config = json.load(f)
            f.close()
        self.id = id # a number associated with this particular donk. this is used for identifying this donk compared to other donks

        # shape and kinematics
        super().__init__(self.config["init_pos"][0], self.config["init_pos"][1], self.config["init_size"][0], self.config["init_size"][1], self.config["image_path"])
        self.vel = np.array([0, 0], dtype=np.float32)
        self.accel = np.array([0, 0], dtype=np.float32)
        self.init_max_speed = self.config["max_speed"]
        self.max_speed = self.init_max_speed
        self.accel0 = self.config["accel"]
        self.scale = self.config["init_scale"]

        self.input_type = "keyboard"

        # input - keyboard
        self.left = False
        self.right = False
        self.up = False
        self.down = False
        self.shoot_left = False
        self.shoot_right = False
        self.shoot_up = False
        self.shoot_down = False
        self.sprinting = False

        # input - controller
        self.motion = np.array([0.0, 0.0]) # left joystick input
        self.shoot_vector = np.array([0.0, 0.0]) # right joystick input
        self.shoot_power = 0.0 # shoot power input, from 0->1

        # input - universal
        self.action = False

        # shooting
        self.shoot_angle = 0
        self.angle_sensitivity = self.config["angle_sensitivity"] # each frame, if an angle changing input gets played, change the angle by this amount
        self.min_power = self.config["min_power"]
        self.max_power = self.config["max_power"]
        self.power_sensitivity = self.config["power_sensitivity"] # each frame, if a a power changing input gets played, change the power by this amount
        self.power = (self.max_power + self.min_power) * 0.5 # the actual power with which the donk will hit the ball
        self.arrow_img = self.load_image(self.config["arrow_location"])
        self.min_arrow_scale = self.config["arrow_min_scale"]
        self.max_arrow_scale = self.config["arrow_max_scale"]
        self.arrow_dist = self.config["arrow_dist"]

        # actions
        self.action_freq = self.config["action_freq"]
        self.action_cooldown = 0 # action cooldown is used to track what the current time before 

        # renderings
        self.shoot_arrow_scale = self.config["shoot_arrow_scale"] # how much to scale the shooting vector by

    def update(self):
        # handle inputs - keyboard
        self.accel = np.array([0.0,0.0])
        if self.input_type == "keyboard":
            if self.shoot_left:
                self.shoot_angle -= self.angle_sensitivity
                if self.shoot_angle < 0:
                    self.shoot_angle += np.pi * 2
            if self.shoot_right:
                self.shoot_angle += self.angle_sensitivity
                if self.shoot_angle > 2 * np.pi:
                    self.shoot_angle -= np.pi * 2
            if self.shoot_up:
                self.power += self.angle_sensitivity
                if self.power > self.max_power:
                    self.power = self.max_power
            if self.shoot_down:
                self.power -= self.angle_sensitivity
                if self.power < self.min_power:
                    self.power = self.min_power
            if self.sprinting: # sprinting
                self.max_speed = self.init_max_speed
            else:
                self.max_speed = self.init_max_speed / 2
            # set acceleration vector - should have magnitude self.accel0
            self.accel = np.array([self.right - self.left + 0, self.down - self.up + 0], dtype=np.float32) * self.accel0
            if (not self.up or not self.down) and (not self.left or not self.right):
                self.accel /= np.sqrt(2)
        elif self.input_type == "controller":
            # handle inputs - controller
            if np.linalg.norm(self.motion) > 0.1: # if the joystick is away from center by more than 0.1, this is motion (also implies a controller is being used)
                self.accel = self.motion * self.accel0
            self.power = pygame.math.lerp(self.min_power, self.max_power, self.shoot_power)
            if np.linalg.norm(self.shoot_vector) > 0.1 and self.action_cooldown <= 0: # if the joystick is away from the center by more than 0.1, this is motion
                self.shoot_angle = math.atan2(self.shoot_vector[0], self.shoot_vector[1]) - np.pi / 2.0

        # handle friction
        fric = self.vel * (self.accel0 / self.max_speed)
        self.accel -= fric

        # update motion
        self.vel += self.accel
        self.pos += self.vel

        # decrease action cooldown if necessary
        if self.action_cooldown > 0:
            self.action_cooldown -= 1

    def render(self, screen, cam):
        # render the donk itself
        super().render(screen, cam)

        # render the shoot vector
        donk_screen_pos = (self.pos * cam.scale) - (cam.pos * cam.scale - cam.size * 0.5)
        donk_shoot_vector = np.array([np.cos(self.shoot_angle), np.sin(self.shoot_angle)])
        donk_shoot_vector *= cam.scale * self.scale * self.power * self.shoot_arrow_scale

        # transformations!
        scale = pygame.math.lerp(self.min_arrow_scale, self.max_arrow_scale, self.power / self.max_power)
        img = pygame.transform.scale_by(self.arrow_img, cam.scale * scale)
        img = pygame.transform.rotate(img, -self.shoot_angle * 180 / np.pi - 90)

        img_size = np.array([img.get_rect()[2], img.get_rect()[3]])
        donk_screen_pos -= img_size * 0.5
        donk_screen_pos += (self.arrow_dist + self.arrow_img.get_rect()[3] * 0.5) * np.array([np.cos(self.shoot_angle), np.sin(self.shoot_angle)]) * cam.scale

        screen.blit(img, donk_screen_pos)
        #pygame.draw.line(screen, (255, 255, 255), (donk_screen_pos[0], donk_screen_pos[1]), (donk_screen_pos[0] + donk_shoot_vector[0], donk_screen_pos[1] + donk_shoot_vector[1]))

    """
        given a numpy vector which looks like np.array([x1,x2]), normalize and return it
    """
    def normalize(v):
        norm = np.linalg.norm(v)
        if norm == 0:
            return v  # zero vector has no direction, so return it unchanged
        return v / norm