import pygame
import os
from Character import Character
from Shuriken import Shuriken
from Fireball import Fireball


# --- Game setup ---
WINDOW_SIZE = (1000, 600)   # Width and height of the game window
FPS = 60                    # Frames per second (how many times per second the screen updates)

pygame.init()   # Start up Pygame
screen = pygame.display.set_mode(WINDOW_SIZE)   # Create the game window
pygame.display.set_caption("Ninja Game")        # Title of the window
clock = pygame.time.Clock()                     # A clock to control the frame rate

# --- Paths ---
base_path = os.path.dirname(__file__)                 # Folder where this file is located
images_path = os.path.join(base_path, "images")       # Path to the images folder

# --- Background setup ---
bg_path = os.path.join(images_path, "background.png") # Path to background image
background = pygame.image.load(bg_path).convert()     # Load image into memory
background = pygame.transform.scale(background, WINDOW_SIZE)  # Scale to fit window size

# --- Player setup ---
player = Character(images_path, WINDOW_SIZE)   # Create a player object from the Character class
all_player_sprites = pygame.sprite.Group(player)  # Put the player into a sprite group (easier to update/draw)

# --- Shurikens (player's weapons) ---
shurikens = pygame.sprite.Group()   # Group that will hold all thrown shurikens

# --- Fireballs (enemy projectiles) ---
fireballs = pygame.sprite.Group()   # Group that will hold all fireballs
FIREBALL_EVENT = pygame.USEREVENT + 2  # Custom event for spawning fireballs
pygame.time.set_timer(FIREBALL_EVENT, 1500)  # Every 1.5 seconds, spawn a fireball

# --- Ammo display (shuriken icon) ---
shuriken_icon_path = os.path.join(images_path, "shuriken.png")  # Path to shuriken image
shuriken_icon = pygame.image.load(shuriken_icon_path).convert_alpha()  # Load image with transparency
shuriken_icon = pygame.transform.scale(shuriken_icon, (30, 30))       # Resize for HUD display

def draw_ammo(screen, icon, count):
    """Draw the shuriken icons in the corner of the screen to show how many are left."""
    padding = 5
    for i in range(count):
        x = 10 + i * (icon.get_width() + padding)   # Spread icons horizontally
        y = 10
        screen.blit(icon, (x, y))

# --- Timer & score setup ---
start_ticks = pygame.time.get_ticks()  # Record start time (milliseconds since game started)
font = pygame.font.SysFont(None, 40)   # Font for text (None = default system font)
score = 0                              # Score starts at 0

# --- Main game loop ---
running = True
while running:
    # --- Handle events (keyboard, mouse, timers, quit) ---
    for event in pygame.event.get():
        if event.type == pygame.QUIT:     # Close window
            running = False
        elif event.type == FIREBALL_EVENT:  # Every 1.5s, spawn a fireball
            fireballs.add(Fireball(images_path, WINDOW_SIZE[0], WINDOW_SIZE[1]))

    # --- Keep player inside window ---
    if player.rect.left < 0:  # Prevent moving out of the left side
        player.rect.left = 0
    if player.rect.right > WINDOW_SIZE[0]:  # Prevent moving out of the right side
        player.rect.right = WINDOW_SIZE[0]

    # --- Spawn shuriken after player throws one ---
    if player.shuriken_to_spawn:
        if player.facing_right:   # If facing right, spawn on the right side
            pos = (player.rect.right + 10, player.rect.centery)
        else:                     # If facing left, spawn on the left side
            pos = (player.rect.left - 10, player.rect.centery)
        shurikens.add(Shuriken(images_path, pos, facing_right=player.facing_right))
        player.shuriken_to_spawn = False   # Reset flag so it doesn’t spawn endlessly

    # --- Update game objects ---
    all_player_sprites.update()   # Update player
    shurikens.update()            # Update shurikens
    fireballs.update()            # Update fireballs

    # --- Handle collisions ---
    # If a fireball collides with a shuriken, remove both and add to score
    collisions = pygame.sprite.groupcollide(fireballs, shurikens, True, True)
    score += len(collisions)  # 1 point for each fireball destroyed

    # If fireball hits player → player dies
    if not player.is_dead:
        if pygame.sprite.spritecollide(player, fireballs, False):
            player.die()

    # --- Draw everything on the screen ---
    screen.blit(background, (0, 0))     # Draw background first
    all_player_sprites.draw(screen)     # Draw player
    shurikens.draw(screen)              # Draw shurikens
    fireballs.draw(screen)              # Draw fireballs

    # Draw ammo (shuriken count)
    draw_ammo(screen, shuriken_icon, player.shurikens_left)

    # --- Draw survival timer ---
    if not player.is_dead:
        seconds = (pygame.time.get_ticks() - start_ticks) // 1000   # Seconds since start
    timer_surf = font.render(f"Time: {seconds}s", True, (255, 255, 255))  # White text
    timer_rect = timer_surf.get_rect(topright=(WINDOW_SIZE[0] - 20, 20))
    screen.blit(timer_surf, timer_rect)

    # --- Draw score ---
    score_surf = font.render(f"Score: {score}", True, (255, 255, 0))  # Yellow text
    score_rect = score_surf.get_rect(topright=(WINDOW_SIZE[0] - 20, 60))
    screen.blit(score_surf, score_rect)

    # --- Refresh screen ---
    pygame.display.flip()
    clock.tick(FPS)   # Keep game running at 60 FPS

pygame.quit()  # Exit Pygame cleanly