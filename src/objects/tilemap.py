import json
import pygame
import numpy as np

class TileMap():
    def __init__(self, tilemap):
        """
            tilemap should be a dictionary with some attributes
        """
        self.size = np.array([tilemap["width"], tilemap["height"]], dtype=int)
        self.tile_size = tilemap["tile_size"] # the size in pixels of each tile
        self.tileset = self.load_tileset(tilemap["tileset"]) # the definitions of each tile as a dictionary
        self.map = tilemap["data"]
        self.map_name = tilemap["name"]
        self.image = pygame.Surface(np.asarray(self.size * self.tile_size), pygame.SRCALPHA)

        # render the tilemap as an image at startup, so you don't have to redo this computation every frame
        for tx in reversed(range(0, self.size[0])):
            for ty in range(0, self.size[1]):
                tile = self.get_tile_image((tx, ty)) # the image of the tile to draw at this location
                x = tx * self.tile_size
                y = ty * self.tile_size
                self.image.blit(tile, (x, y))
        # render the tilemap as an image at startup, so you don't have to redo this computation every frame
        for tx in reversed(range(0, self.size[0])):
            for ty in range(0, self.size[1]):
                if self.map[ty][tx] == 1:
                    tile = self.get_tile_image((tx, ty)) # the image of the tile to draw at this location
                    x = tx * self.tile_size
                    y = ty * self.tile_size
                    self.image.blit(tile, (x, y))
        for tx in reversed(range(0, self.size[0])):
            for ty in range(0, self.size[1]):
                if self.map[ty][tx] == 3:
                    tile = self.get_tile_image((tx, ty)) # the image of the tile to draw at this location
                    x = tx * self.tile_size
                    y = ty * self.tile_size
                    self.image.blit(tile, (x, y))

    def get_tile_image(self, pos):
        """
            returns the image associated with the tile at location x, y in the tilemap
            pos is like (x, y)
        """
        return self.tileset["IDs"][self.map[pos[1]][pos[0]]]["image"]

    def load_tileset(self, file_location):
        """
            returns the dictionary with the associated tileset
        """
        with open(file_location) as f:
            tileset = json.load(f)
            f.close()

        # now we want to change tileset["IDs"][i]["image"] to be a pygame.image instead of the path to that image
        for tiletype in tileset["IDs"]: # tiletype is a dictionary
            tiletype["image"] = pygame.image.load(tiletype["image"])
        return tileset

    def get_tile_from_point(self, point):
        """
            given a position in the world, returns the corresponding tile id associated with that position
            I CODED THIS WHILE WATCHING OBSESSION AAAH I AM SO SCARED RIGHT NOW
        """
        point = np.array(point)
        tile_pos = np.asarray(point / self.tile_size, dtype=int)
        return tile_pos