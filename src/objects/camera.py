import pygame
import numpy as np
import json

class Camera:
    def __init__(self, width, height, conf):
        # load the config as a json file. this gets turned into a dictionary
        self.config = None
        with open(conf) as f:
            self.config = json.load(f)
            f.close()
        
        self.size = np.array([width, height], dtype=int) # width and height of screen in pixels
        self.pos = np.array([self.config["init_pos"][0], self.config["init_pos"][1]], dtype=int)
        self.scale = self.config["init_scale"]

        # render the map at startup, save it as an image...

    def render(self, screen, tilemap, sprites):
        # render the tilemap image at the correct location
        tilemap_pos = (self.size * 0.5) - (self.pos * self.scale)

        # scale the image by the camera scale
        img = pygame.transform.scale_by(tilemap.image, self.scale)

        # blit the image onto the main screen
        screen.blit(img, tilemap_pos)

        # also render sprites
        for sprite in sprites:
            sprite.render(screen, self)