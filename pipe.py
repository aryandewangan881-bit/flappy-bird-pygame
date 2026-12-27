from random import randint
import pygame as pg
from bird import scale_surface


class Pipe:
    """Scrolling top and bottom pipe pair with score-passing tracking."""

    def __init__(self, scale_factor, move_speed, spawn_x=600, gap=190):
        self.img_up = scale_surface(
            pg.image.load("assets/pipeup.png").convert_alpha(), scale_factor
        )
        self.img_down = scale_surface(
            pg.image.load("assets/pipedown.png").convert_alpha(), scale_factor
        )

        self.rect_up = self.img_up.get_rect()
        self.rect_down = self.img_down.get_rect()

        self.pos_x = float(spawn_x)
        self.move_speed = move_speed
        self.gap = gap
        self.passed = False

        # Random vertical opening kept safely inside visible sky
        self.rect_up.y = randint(270, 495)
        self.rect_up.x = spawn_x
        self.rect_down.y = self.rect_up.y - self.gap - self.rect_down.height
        self.rect_down.x = spawn_x

    def update(self, dt):
        self.pos_x -= self.move_speed * dt
        x = int(self.pos_x)
        self.rect_up.x = x
        self.rect_down.x = x

    def draw(self, surface):
        surface.blit(self.img_up, self.rect_up)
        surface.blit(self.img_down, self.rect_down)

    def collides_with(self, hitbox):
        return hitbox.colliderect(self.rect_up) or hitbox.colliderect(self.rect_down)

    def is_offscreen(self):
        return self.rect_up.right < 0
