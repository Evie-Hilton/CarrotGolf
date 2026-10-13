from src.objects.sprite import Sprite
import os

class AnimatedSprite(Sprite):
    # image path is actually a path to a folder containing all images in the animation
    def __init__(self, x, y, w, h, image_path, animation_freq):
        super().__init__(x, y, w, h, image_path)
        self.image = self.load_image(image_path)
        self.frame = 0

    def load_image(self, path):
        img = []
        for file in os.listdir(path):
            img.append(super().load_image(file))
        return img

    def get_image(self):
        return self.image[self.frame]