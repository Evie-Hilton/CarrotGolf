from src.objects.sprite import Sprite
import numpy as np
import json

class Ball(Sprite):
    def __init__(self, conf):
        self.config = None
        with open(conf) as f:
            self.config = json.load(f)
            f.close()
        
        super().__init__(self.config["init_pos"][0], self.config["init_pos"][1], self.config["init_size"][0], self.config["init_size"][1], self.config["image_path"])
        self.vel = np.array([0, 0], dtype=np.float32)
        self.accel = np.array([0, 0], dtype=np.float32)

        self.last_hit_pos = np.copy(self.pos) # the position of the ball the last time the ball was hit

        self.scale = self.config["init_scale"]

        self.friction = self.config["friction"]
        self.max_speed = self.config["max_speed"] # just keep track of the maximum speed recorded so far

        self.players = [] # each ball should have a list of players associated with it. 

    def update(self): 
        fric = self.vel * (self.friction / self.max_speed)
        self.vel += (self.accel - fric)
        self.pos += self.vel
        return super().update()

    """
        Given a donk who is currently hitting this ball, this function
        determines how the ball hit should be resolved. In this case,
        we add the donk's velocity to this ball's velocity, as well as 
        check what input the donk has and also push the ball with a speed
        in the input direction.
    """
    def hit_ball(self, donk):
        # add the donks velocity to the ball's velocity
        self.vel += donk.vel

        # add the power and angle of the donk to this ball's velocity
        self.vel += np.array([donk.power * np.cos(donk.shoot_angle), donk.power * np.sin(donk.shoot_angle)], dtype=np.float32)

        # store the position of the ball
        self.last_hit_pos = np.copy(self.pos)