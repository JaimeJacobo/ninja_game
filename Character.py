import pygame
import os

class Character(pygame.sprite.Sprite):
    def __init__(self, images_path, window_size, scale=1.3):
        super().__init__()

        # --- Load idle image ---
        idle_path = os.path.join(images_path, "cast", "cast_1.png")
        self.idle_image = pygame.image.load(idle_path).convert_alpha()
        original_size = self.idle_image.get_size()
        new_size = (int(original_size[0]*scale), int(original_size[1]*scale))
        self.idle_image = pygame.transform.scale(self.idle_image, new_size)

        # --- Load run frames ---
        run_folder = os.path.join(images_path, "run")
        self.run_frames = []
        for i in range(1, 9):
            path = os.path.join(run_folder, f"run_{i}.png")
            image = pygame.image.load(path).convert_alpha()
            w, h = image.get_size()
            image = pygame.transform.scale(image, (int(w*scale), int(h*scale)))
            self.run_frames.append(image)

        # --- Load jump frames ---
        jump_folder = os.path.join(images_path, "jump")
        self.jump_frames = []
        for i in range(1, 9):
            path = os.path.join(jump_folder, f"jump_{i}.png")
            image = pygame.image.load(path).convert_alpha()
            w, h = image.get_size()
            image = pygame.transform.scale(image, (int(w*scale), int(h*scale)))
            self.jump_frames.append(image)

        # --- Load throw frames ---
        throw_folder = os.path.join(images_path, "cast")
        self.throw_frames = []
        for i in range(1, 7):
            path = os.path.join(throw_folder, f"cast_{i}.png")
            image = pygame.image.load(path).convert_alpha()
            w, h = image.get_size()
            image = pygame.transform.scale(image, (int(w*scale), int(h*scale)))
            self.throw_frames.append(image)

        # --- Load dead frames ---
        dead_folder = os.path.join(images_path, "dead")
        self.dead_frames = []
        for i in range(1, 6):
            path = os.path.join(dead_folder, f"dead_{i}.png")
            image = pygame.image.load(path).convert_alpha()
            w, h = image.get_size()
            image = pygame.transform.scale(image, (int(w*scale), int(h*scale)))
            self.dead_frames.append(image)

        # --- Start with idle ---
        self.image = self.idle_image
        self.rect = self.image.get_rect(topleft=(100, window_size[1]-183))

        # Movement
        self.speed = 5
        self.velocity_y = 0
        self.jump_power = -15
        self.gravity = 0.8
        self.ground_y = self.rect.y
        self.facing_right = True
        self.moving = False

        # Animation
        self.frame_index = 0
        self.animation_speed = 0.15

        # Throwing
        self.throwing = False
        self.throw_frame_index = 0
        self.throw_animation_speed = 0.2
        self.shuriken_to_spawn = False

        # Ammo
        self.max_shurikens = 5
        self.shurikens_left = self.max_shurikens
        self.reloading = False
        self.reload_time = 3.0
        self.reload_timer = 0

        # Death
        self.is_dead = False
        self.dead_index = 0
        self.dead_anim_speed = 0.15
        self.last_dead_update = 0

    # Call this when a fireball hits the player
    def die(self):
        if not self.is_dead:
            self.is_dead = True
            self.dead_index = 0
            self.last_dead_update = pygame.time.get_ticks()

    def update(self):
        if self.is_dead:
            # --- Death animation ---
            now = pygame.time.get_ticks()
            if now - self.last_dead_update > self.dead_anim_speed * 1000:
                self.last_dead_update = now
                if self.dead_index < len(self.dead_frames) - 1:
                    self.dead_index += 1

            self.image = (self.dead_frames[self.dead_index] if self.facing_right
                          else pygame.transform.flip(self.dead_frames[self.dead_index], True, False))

            # --- Gravity after death ---
            death_ground_y = self.ground_y + 50  # fall 100 px below normal ground
            if self.rect.y < death_ground_y:
                self.velocity_y += self.gravity
                self.rect.y += self.velocity_y
                if self.rect.y >= death_ground_y:
                    self.rect.y = death_ground_y
                    self.velocity_y = 0
            return  # Skip normal controls when dead

        keys = pygame.key.get_pressed()

        # --- Start throw ---
        if keys[pygame.K_f] and not self.throwing:
            if self.shurikens_left > 0 and not self.reloading:
                self.throwing = True
                self.throw_frame_index = 0
                self.shuriken_to_spawn = True
                self.shurikens_left -= 1
                if self.shurikens_left == 0:
                    self.reloading = True
                    self.reload_timer = 0

        # --- Horizontal movement ---
        if not self.throwing:
            if keys[pygame.K_d] or keys[pygame.K_RIGHT]:
                self.rect.x += self.speed
                self.moving = True
                self.facing_right = True
            elif keys[pygame.K_a] or keys[pygame.K_LEFT]:
                self.rect.x -= self.speed
                self.moving = True
                self.facing_right = False
            else:
                self.moving = False
                self.frame_index = 0
        else:
            self.moving = False

        # --- Jump ---
        if keys[pygame.K_SPACE] and self.rect.y >= self.ground_y:
            self.velocity_y = self.jump_power

        # Gravity
        self.velocity_y += self.gravity
        self.rect.y += self.velocity_y
        if self.rect.y >= self.ground_y:
            self.rect.y = self.ground_y
            self.velocity_y = 0

        # Reload ammo
        if self.reloading:
            self.reload_timer += 1 / 60
            if self.reload_timer >= self.reload_time:
                self.shurikens_left = self.max_shurikens
                self.reloading = False

        # --- Normal animations ---
        if self.throwing:
            self.throw_frame_index += self.throw_animation_speed
            if self.throw_frame_index >= len(self.throw_frames):
                self.throw_frame_index = 0
                self.throwing = False
            frame = self.throw_frames[int(self.throw_frame_index)]
            self.image = frame if self.facing_right else pygame.transform.flip(frame, True, False)

        elif self.rect.y < self.ground_y:
            self.frame_index += self.animation_speed
            if self.frame_index >= len(self.jump_frames):
                self.frame_index = 0
            frame = self.jump_frames[int(self.frame_index)]
            self.image = frame if self.facing_right else pygame.transform.flip(frame, True, False)

        elif self.moving:
            self.frame_index += self.animation_speed
            if self.frame_index >= len(self.run_frames):
                self.frame_index = 0
            frame = self.run_frames[int(self.frame_index)]
            self.image = frame if self.facing_right else pygame.transform.flip(frame, True, False)

        else:
            self.image = (self.idle_image if self.facing_right
                          else pygame.transform.flip(self.idle_image, True, False))