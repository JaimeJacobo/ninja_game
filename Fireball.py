import pygame
import os
import random

class Fireball(pygame.sprite.Sprite):
    def __init__(self, images_path, window_width, window_height, speed=5, scale=0.2):
        super().__init__()

        fire_path = os.path.join(images_path, "fire")
        self.frames = []
        for i in range(1, 7):
            img = pygame.image.load(
                os.path.join(fire_path, f"fire_{i}.png")
            ).convert_alpha()

            # Scale to ~30% of original size
            w, h = img.get_size()
            img = pygame.transform.scale(img, (int(w * scale), int(h * scale)))
            self.frames.append(img)

        self.frame_index = 0
        self.image = self.frames[self.frame_index]
        self.rect = self.image.get_rect()

        # Spawn randomly from left or right side
        self.direction = random.choice(["left", "right"])
        # Only bottom half of the screen, but not too low
        y_pos = random.randint(window_height // 2, window_height - 150)  # 150 px from bottom

        if self.direction == "left":  # moving left -> appears on right
            self.rect.right = window_width + self.rect.width
            self.speed_x = -speed
            # Flip frames horizontally
            self.frames = [pygame.transform.flip(frame, True, False) for frame in self.frames]
        else:  # moving right -> appears on left
            self.rect.left = -self.rect.width
            self.speed_x = speed

        self.rect.centery = y_pos

        # ---- Shrink hitbox by 20 % ----
        shrink_w = int(self.rect.width * 0.2)
        shrink_h = int(self.rect.height * 0.2)
        self.rect.inflate_ip(-shrink_w, -shrink_h)
        # This reduces both width and height by the given amounts.

        # Faster animation: 0.15 s per frame
        self.animation_time = 150  # milliseconds
        self.last_update = pygame.time.get_ticks()

    def update(self):
        # Move
        self.rect.x += self.speed_x

        # Animate frames
        now = pygame.time.get_ticks()
        if now - self.last_update > self.animation_time:
            self.last_update = now
            self.frame_index = (self.frame_index + 1) % len(self.frames)
            self.image = self.frames[self.frame_index]

        # Remove if off-screen
        if self.direction == "left" and self.rect.right < -100:
            self.kill()
        elif self.direction == "right" and self.rect.left > 1100:
            self.kill()