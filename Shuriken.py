import pygame
import os

class Shuriken(pygame.sprite.Sprite):
    def __init__(self, images_path, start_pos, facing_right=True, speed=10, scale=0.08):
        super().__init__()

        # Load image
        path = os.path.join(images_path, "shuriken.png")
        image = pygame.image.load(path).convert_alpha()
        orig_size = image.get_size()
        new_size = (int(orig_size[0]*scale), int(orig_size[1]*scale))
        image = pygame.transform.scale(image, new_size)
        self.original_image = image

        # Flip if facing left
        if not facing_right:
            self.original_image = pygame.transform.flip(self.original_image, True, False)

        self.image = self.original_image
        self.rect = self.image.get_rect(center=start_pos)

        # Movement
        self.speed = speed if facing_right else -speed

        # Rotation
        self.angle = 0
        self.rotation_speed = 15 if facing_right else -15

    def update(self):
        self.rect.x += self.speed

        # Rotate
        self.angle = (self.angle + self.rotation_speed) % 360
        self.image = pygame.transform.rotate(self.original_image, self.angle)
        old_center = self.rect.center
        self.rect = self.image.get_rect(center=old_center)

        # Remove off-screen
        if self.rect.right < 0 or self.rect.left > 1000:
            self.kill()