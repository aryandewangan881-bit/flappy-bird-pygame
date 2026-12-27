import os
import sys
import time
import pygame as pg
from bird import Bird, scale_surface
from pipe import Pipe

WINDOW_WIDTH = 600
WINDOW_HEIGHT = 768
GROUND_Y = 568
SCALE_FACTOR = 1.5
MOVE_SPEED = 240.0
PIPE_SPAWN_INTERVAL = 1.55
HIGH_SCORE_FILE = "high_score.txt"


class Game:
    """Main Flappy Bird game loop with states, scoring, audio, and restart flow."""

    def __init__(self, base_dir=None):
        if base_dir:
            os.chdir(base_dir)

        pg.init()
        pg.display.set_caption("Flappy Bird — Pygame")

        self.win = pg.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
        self.clock = pg.time.Clock()
        self.scale_factor = SCALE_FACTOR
        self.move_speed = MOVE_SPEED
        self.state = "ready"  # "ready" | "playing" | "game_over"

        self.bird = Bird(self.scale_factor, start_pos=(135, 280))
        self.pipes = []
        self.pipe_timer = 0.0

        self.score = 0
        self.high_score = self._load_high_score()

        self._load_assets()
        self._load_fonts()
        self._load_sounds()

    def _load_assets(self):
        self.bg_img = scale_surface(pg.image.load("assets/bg.png").convert(), self.scale_factor)
        ground_img = scale_surface(pg.image.load("assets/ground.png").convert(), self.scale_factor)
        self.ground1_img = ground_img
        self.ground2_img = ground_img

        self.ground1_x = 0.0
        self.ground2_x = float(ground_img.get_width())
        self.ground_width = ground_img.get_width()

    def _load_fonts(self):
        font_path = os.path.join("assets", "font.ttf")
        try:
            self.font_score = pg.font.Font(font_path, 48)
            self.font_title = pg.font.Font(font_path, 44)
            self.font_body = pg.font.Font(font_path, 20)
            self.font_small = pg.font.Font(font_path, 16)
        except (FileNotFoundError, pg.error):
            self.font_score = pg.font.SysFont("arial", 48, bold=True)
            self.font_title = pg.font.SysFont("arial", 42, bold=True)
            self.font_body = pg.font.SysFont("arial", 22, bold=True)
            self.font_small = pg.font.SysFont("arial", 18)

    def _load_sounds(self):
        self.sfx = {"flap": None, "score": None, "dead": None}
        try:
            if not pg.mixer.get_init():
                pg.mixer.init()
            self.sfx["flap"] = pg.mixer.Sound(os.path.join("assets", "sfx", "flap.wav"))
            self.sfx["score"] = pg.mixer.Sound(os.path.join("assets", "sfx", "score.wav"))
            self.sfx["dead"] = pg.mixer.Sound(os.path.join("assets", "sfx", "dead.wav"))
            for sound in self.sfx.values():
                sound.set_volume(0.45)
        except (FileNotFoundError, pg.error):
            # Audio device may be unavailable on headless systems
            pass

    def _play_sound(self, key):
        sound = self.sfx.get(key)
        if sound is not None:
            try:
                sound.play()
            except pg.error:
                pass

    def _load_high_score(self):
        try:
            with open(HIGH_SCORE_FILE, "r", encoding="utf-8") as fh:
                return int(fh.read().strip())
        except (FileNotFoundError, ValueError, OSError):
            return 0

    def _save_high_score(self):
        try:
            with open(HIGH_SCORE_FILE, "w", encoding="utf-8") as fh:
                fh.write(str(self.high_score))
        except OSError:
            pass

    def reset_run(self, start_immediately=True):
        self.pipes.clear()
        self.pipe_timer = 0.25
        self.score = 0
        self.bird.reset()
        self.state = "playing" if start_immediately else "ready"
        if start_immediately:
            self.bird.flap()
            self._play_sound("flap")

    def trigger_action(self):
        if self.state == "ready":
            self.state = "playing"
            self.bird.flap()
            self._play_sound("flap")
        elif self.state == "playing":
            self.bird.flap()
            self._play_sound("flap")
        elif self.state == "game_over":
            self.reset_run(start_immediately=True)

    def handle_events(self):
        for event in pg.event.get():
            if event.type == pg.QUIT:
                return False
            if event.type == pg.KEYDOWN:
                if event.key == pg.K_ESCAPE:
                    return False
                if event.key in (pg.K_SPACE, pg.K_UP, pg.K_RETURN):
                    self.trigger_action()
                elif event.key == pg.K_r and self.state == "game_over":
                    self.reset_run(start_immediately=True)
            if event.type == pg.MOUSEBUTTONDOWN and event.button == 1:
                self.trigger_action()
        return True

    def update(self, dt):
        # Scroll ground continuously except after collision
        if self.state in ("ready", "playing"):
            self.ground1_x -= self.move_speed * dt
            self.ground2_x -= self.move_speed * dt
            if self.ground1_x + self.ground_width <= 0:
                self.ground1_x = self.ground2_x + self.ground_width
            if self.ground2_x + self.ground_width <= 0:
                self.ground2_x = self.ground1_x + self.ground_width

        self.bird.update(dt, GROUND_Y, mode=self.state)

        if self.state != "playing":
            return

        # Spawn pipes on a steady delta-time interval
        self.pipe_timer -= dt
        if self.pipe_timer <= 0:
            self.pipes.append(Pipe(self.scale_factor, self.move_speed, spawn_x=WINDOW_WIDTH))
            self.pipe_timer = PIPE_SPAWN_INTERVAL

        bird_hitbox = self.bird.get_hitbox()
        for pipe in self.pipes:
            pipe.update(dt)

            # Award point once bird clears the pipe
            if not pipe.passed and pipe.rect_up.right < bird_hitbox.left:
                pipe.passed = True
                self.score += 1
                self._play_sound("score")
                if self.score > self.high_score:
                    self.high_score = self.score
                    self._save_high_score()

            if pipe.collides_with(bird_hitbox):
                self._end_game()
                return

        self.pipes = [p for p in self.pipes if not p.is_offscreen()]

        # Ground collision
        if self.bird.rect.bottom >= GROUND_Y:
            self._end_game()

    def _end_game(self):
        self.state = "game_over"
        self._play_sound("dead")

    def _draw_outlined_text(self, text, font, color, center, outline_color=(15, 23, 42)):
        base = font.render(text, True, color)
        outline = font.render(text, True, outline_color)
        rect = base.get_rect(center=center)
        for dx, dy in ((-2, 0), (2, 0), (0, -2), (0, 2)):
            self.win.blit(outline, rect.move(dx, dy))
        self.win.blit(base, rect)

    def _draw_panel(self, rect):
        overlay = pg.Surface((rect.width, rect.height), pg.SRCALPHA)
        overlay.fill((15, 23, 42, 200))
        pg.draw.rect(overlay, (251, 191, 36, 230), overlay.get_rect(), width=3, border_radius=14)
        self.win.blit(overlay, rect.topleft)

    def draw(self):
        self.win.blit(self.bg_img, (0, -300))

        for pipe in self.pipes:
            pipe.draw(self.win)

        self.win.blit(self.ground1_img, (int(self.ground1_x), GROUND_Y))
        self.win.blit(self.ground2_img, (int(self.ground2_x), GROUND_Y))
        self.win.blit(self.bird.image, self.bird.rect)

        if self.state == "playing":
            self._draw_outlined_text(
                str(self.score), self.font_score, (255, 255, 255), (WINDOW_WIDTH // 2, 72)
            )
        elif self.state == "ready":
            self._draw_outlined_text(
                "FLAPPY BIRD", self.font_title, (255, 224, 102), (WINDOW_WIDTH // 2, 165)
            )
            self._draw_outlined_text(
                "SPACE / ENTER / CLICK TO FLY",
                self.font_small,
                (255, 255, 255),
                (WINDOW_WIDTH // 2, 410),
            )
            if self.high_score > 0:
                self._draw_outlined_text(
                    f"BEST: {self.high_score}",
                    self.font_body,
                    (167, 243, 208),
                    (WINDOW_WIDTH // 2, 455),
                )
        elif self.state == "game_over":
            panel = pg.Rect(0, 0, 340, 210)
            panel.center = (WINDOW_WIDTH // 2, 290)
            self._draw_panel(panel)

            self._draw_outlined_text(
                "GAME OVER", self.font_title, (248, 113, 113), (WINDOW_WIDTH // 2, 232)
            )
            score_surf = self.font_body.render(f"SCORE : {self.score}", True, (255, 255, 255))
            best_surf = self.font_body.render(f"BEST  : {self.high_score}", True, (253, 224, 71))
            hint_surf = self.font_small.render("PRESS R / ENTER / CLICK", True, (203, 213, 225))
            self.win.blit(score_surf, score_surf.get_rect(center=(WINDOW_WIDTH // 2, 290)))
            self.win.blit(best_surf, best_surf.get_rect(center=(WINDOW_WIDTH // 2, 326)))
            self.win.blit(hint_surf, hint_surf.get_rect(center=(WINDOW_WIDTH // 2, 368)))

    def run(self):
        last_time = time.perf_counter()
        running = True
        while running:
            now = time.perf_counter()
            dt = min(now - last_time, 0.05)  # Guard against window-drag spikes
            last_time = now

            running = self.handle_events()
            self.update(dt)
            self.draw()

            pg.display.flip()
            self.clock.tick(60)

        pg.quit()
        sys.exit(0)


if __name__ == "__main__":
    game = Game(base_dir=os.path.dirname(os.path.abspath(__file__)))
    game.run()
