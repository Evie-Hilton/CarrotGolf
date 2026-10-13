import pygame
import numpy as np

"""
    A sprite is an object that has position, size, and image (image size should equal sprite size).
    A sprite potentially has multiple frames of animation, and an animation speed
"""
class Sprite():
    def __init__(self, x, y, w, h, image_path):
        self.pos = np.array([x, y], dtype=np.float32)
        self.size = np.array([w, h], dtype=np.float32)
        self.image = self.load_image(image_path)
        self.scale = 1

    def load_image(self, path):
        return pygame.image.load(path)

    """
        Every sprite should have an update function. It should be overridden in the sprite's respective class
    """
    def update(self):
        pass

    """
        A generic sprite just gets it's image returned. If you want animation, specify so in sub-classes
    """
    def get_image(self):
        return self.image

    def render(self, screen, cam):
        sprite_image = self.get_image()
        img = pygame.transform.scale_by(sprite_image, cam.scale * self.scale)
        # we want the distance between the sprite's position and the top left of the screen, and then we also correct for the size of the sprite
        topleft_position = (self.pos * cam.scale) - (cam.pos * cam.scale - cam.size * 0.5) - (self.size * self.scale * cam.scale * 0.5)
        screen.blit(img, topleft_position)