import math
import pygame as pg


def scale_surface(surface, scale_factor):
    """Scale a surface using a compatibility-safe helper for Pygame 2.x."""
    width = max(1, int(surface.get_width() * scale_factor))
    height = max(1, int(surface.get_height() * scale_factor))
    return pg.transform.smoothscale(surface, (width, height))


class Bird(pg.sprite.Sprite):
    """Player-controlled bird sprite with delta-time physics and tilt animation."""

    def __init__(self, scale_factor, start_pos=(120, 260)):
        super().__init__()
        self.start_pos = start_pos
        self.frames = [
            scale_surface(pg.image.load("assets/birdup.png").convert_alpha(), scale_factor),
            scale_surface(pg.image.load("assets/birddown.png").convert_alpha(), scale_factor),
        ]
        self.frame_index = 0
        self.anim_timer = 0.0
        self.bob_timer = 0.0

        self.base_image = self.frames[0]
        self.image = self.base_image
        self.rect = self.image.get_rect(center=start_pos)

        self.pos_y = float(self.rect.centery)
        self.y_velocity = 0.0
        self.gravity = 980.0
        self.flap_velocity = 350.0
        self.max_fall_speed = 620.0
        self.active = False

    def reset(self):
        self.frame_index = 0
        self.anim_timer = 0.0
        self.bob_timer = 0.0
        self.base_image = self.frames[0]
        self.image = self.base_image
        self.rect = self.image.get_rect(center=self.start_pos)
        self.pos_y = float(self.rect.centery)
        self.y_velocity = 0.0
        self.active = False

    def flap(self):
        self.y_velocity = -self.flap_velocity

    def update(self, dt, ground_y, mode="playing"):
        # Animate wings in ready and playing states
        if mode in ("ready", "playing"):
            self.anim_timer += dt
            if self.anim_timer >= 0.12:
                self.anim_timer = 0.0
                self.frame_index = (self.frame_index + 1) % len(self.frames)
                self.base_image = self.frames[self.frame_index]

        if mode == "ready":
            self.bob_timer += dt
            self.pos_y = self.start_pos[1] + math.sin(self.bob_timer * 4.5) * 8.0
            self.rect = self.base_image.get_rect(center=(self.start_pos[0], int(self.pos_y)))
            self.image = self.base_image
            return

        if mode == "playing":
            self.y_velocity = min(self.y_velocity + self.gravity * dt, self.max_fall_speed)
            self.pos_y += self.y_velocity * dt

            half_h = self.base_image.get_height() / 2
            if self.pos_y < half_h:
                self.pos_y = half_h
                self.y_velocity = 0.0

            if self.pos_y + half_h > ground_y:
                self.pos_y = ground_y - half_h

            angle = max(-70.0, min(28.0, -self.y_velocity * 0.085))
            self.image = pg.transform.rotate(self.base_image, angle)
            self.rect = self.image.get_rect(center=(self.start_pos[0], int(self.pos_y)))

    def get_hitbox(self):
        """Slightly forgiving hitbox for fair arcade collision feel."""
        return self.rect.inflate(-10, -8)
