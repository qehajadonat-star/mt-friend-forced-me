
import pygame
import random
import math

pygame.init()

WIDTH, HEIGHT = 1000, 700
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("CYBER BLADE - Robot Wars")

clock = pygame.time.Clock()
font = pygame.font.SysFont("consolas", 25)
big_font = pygame.font.SysFont("consolas", 65)

# Colors
BLACK = (5, 8, 20)
CYAN = (0, 230, 255)
PINK = (255, 30, 150)
RED = (255, 50, 50)
WHITE = (240, 250, 255)
GREEN = (0, 255, 120)

player = pygame.Vector2(WIDTH // 2, HEIGHT // 2)
player_hp = 100
player_speed = 4

robots = []
bullets = []
enemy_bullets = []
particles = []

sword_timer = 0
shoot_cooldown = 0
damage_flash = 0
score = 0
game_over = False

mouse_pos = pygame.Vector2(0, 0)
mouse_down = False

def spawn_robot():
    side = random.randint(0, 3)

    if side == 0:
        pos = pygame.Vector2(random.randint(0, WIDTH), -30)
    elif side == 1:
        pos = pygame.Vector2(WIDTH + 30, random.randint(0, HEIGHT))
    elif side == 2:
        pos = pygame.Vector2(random.randint(0, WIDTH), HEIGHT + 30)
    else:
        pos = pygame.Vector2(-30, random.randint(0, HEIGHT))

    robots.append({
        "pos": pos,
        "hp": 3,
        "speed": random.uniform(1.0, 2.0),
        "attack": 0
    })

def particle_burst(pos, color):
    for _ in range(8):
        particles.append({
            "pos": pygame.Vector2(pos),
            "vel": pygame.Vector2(
                random.uniform(-4, 4),
                random.uniform(-4, 4)
            ),
            "life": 25,
            "color": color
        })

for _ in range(5):
    spawn_robot()

running = True

while running:
    clock.tick(60)

    mouse_pos = pygame.Vector2(pygame.mouse.get_pos())

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        if event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 1:
                mouse_down = True

        if event.type == pygame.MOUSEBUTTONUP:
            if event.button == 1:
                mouse_down = False

        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                running = False

            if game_over and event.key == pygame.K_r:
                player = pygame.Vector2(WIDTH // 2, HEIGHT // 2)
                player_hp = 100
                score = 0
                robots.clear()
                bullets.clear()
                enemy_bullets.clear()
                particles.clear()
                game_over = False
                for _ in range(5):
                    spawn_robot()

    if not game_over:
        keys = pygame.key.get_pressed()

        # PLAYER MOVEMENT
        movement = pygame.Vector2(0, 0)

        if keys[pygame.K_w] or keys[pygame.K_UP]:
            movement.y -= 1
        if keys[pygame.K_s] or keys[pygame.K_DOWN]:
            movement.y += 1
        if keys[pygame.K_a] or keys[pygame.K_LEFT]:
            movement.x -= 1
        if keys[pygame.K_d] or keys[pygame.K_RIGHT]:
            movement.x += 1

        if movement.length() > 0:
            player += movement.normalize() * player_speed

        player.x = max(20, min(WIDTH - 20, player.x))
        player.y = max(20, min(HEIGHT - 20, player.y))

        # SWORD - HOLD LEFT CLICK AND SWING BY MOVING MOUSE
        if mouse_down:
            sword_timer = 12

        if sword_timer > 0:
            sword_timer -= 1

            direction = mouse_pos - player

            if direction.length() > 0:
                direction = direction.normalize()
                sword_tip = player + direction * 85

                for robot in robots[:]:
                    if robot["pos"].distance_to(sword_tip) < 65:
                        robot["hp"] -= 1
                        particle_burst(robot["pos"], CYAN)

                        if robot["hp"] <= 0:
                            robots.remove(robot)
                            score += 10

        # GUN - RIGHT CLICK TO SHOOT
        if pygame.mouse.get_pressed()[2] and shoot_cooldown <= 0:
            direction = mouse_pos - player

            if direction.length() > 0:
                direction = direction.normalize()

                bullets.append({
                    "pos": player + direction * 20,
                    "vel": direction * 12
                })

                shoot_cooldown = 12

        if shoot_cooldown > 0:
            shoot_cooldown -= 1

        # BULLETS
        for bullet in bullets[:]:
            bullet["pos"] += bullet["vel"]

            if not screen.get_rect().collidepoint(bullet["pos"]):
                bullets.remove(bullet)
                continue

            for robot in robots[:]:
                if robot["pos"].distance_to(bullet["pos"]) < 25:
                    robot["hp"] -= 1
                    particle_burst(bullet["pos"], PINK)

                    if bullet in bullets:
                        bullets.remove(bullet)

                    if robot["hp"] <= 0:
                        robots.remove(robot)
                        score += 10

                    break

        # ROBOTS
        for robot in robots[:]:
            direction = player - robot["pos"]

            if direction.length() > 0:
                direction = direction.normalize()
                robot["pos"] += direction * robot["speed"]

            robot["attack"] -= 1

            if robot["pos"].distance_to(player) < 35:
                if robot["attack"] <= 0:
                    player_hp -= 10
                    damage_flash = 10
                    robot["attack"] = 40

            if player_hp <= 0:
                game_over = True

        # SPAWN ENEMIES
        if len(robots) < 5 + score // 50:
            if random.random() < 0.025:
                spawn_robot()

        # PARTICLES
        for p in particles[:]:
            p["pos"] += p["vel"]
            p["life"] -= 1

            if p["life"] <= 0:
                particles.remove(p)

        if damage_flash > 0:
            damage_flash -= 1

    # DRAW BACKGROUND
    screen.fill(BLACK)

    # TECH GRID
    for x in range(0, WIDTH, 50):
        pygame.draw.line(screen, (15, 35, 55), (x, 0), (x, HEIGHT))

    for y in range(0, HEIGHT, 50):
        pygame.draw.line(screen, (15, 35, 55), (0, y), (WIDTH, y))

    # PARTICLES
    for p in particles:
        pygame.draw.circle(
            screen,
            p["color"],
            (int(p["pos"].x), int(p["pos"].y)),
            3
        )

    # ROBOTS
    for robot in robots:
        pos = robot["pos"]

        pygame.draw.circle(screen, (40, 45, 65), pos, 23)
        pygame.draw.circle(screen, RED, pos, 23, 3)

        pygame.draw.circle(
            screen, PINK,
            (int(pos.x - 8), int(pos.y - 4)), 4
        )
        pygame.draw.circle(
            screen, PINK,
            (int(pos.x + 8), int(pos.y - 4)), 4
        )

        # Robot health
        pygame.draw.rect(
            screen, RED,
            (pos.x - 20, pos.y - 35, 40, 5)
        )
        pygame.draw.rect(
            screen, GREEN,
            (pos.x - 20, pos.y - 35, 40 * robot["hp"] / 3, 5)
        )

    # BULLETS
    for bullet in bullets:
        pygame.draw.circle(screen, CYAN, bullet["pos"], 6)
        pygame.draw.circle(screen, WHITE, bullet["pos"], 2)

    # PLAYER
    pygame.draw.circle(screen, CYAN, player, 22)
    pygame.draw.circle(screen, WHITE, player, 22, 2)

    # GUN AIMING LINE
    direction = mouse_pos - player

    if direction.length() > 0:
        direction = direction.normalize()
        gun_end = player + direction * 38

        pygame.draw.line(
            screen, WHITE, player, gun_end, 8
        )
        pygame.draw.line(
            screen, CYAN, player, gun_end, 3
        )

    # SWORD
    if sword_timer > 0 and direction.length() > 0:
        sword_end = player + direction * 90

        pygame.draw.line(
            screen, CYAN, player, sword_end, 12
        )
        pygame.draw.line(
            screen, WHITE, player, sword_end, 4
        )

    # PLAYER HP BAR
    pygame.draw.rect(screen, (50, 20, 35), (25, 25, 250, 25))
    pygame.draw.rect(
        screen,
        GREEN if player_hp > 30 else RED,
        (25, 25, 250 * max(0, player_hp) / 100, 25)
    )
    pygame.draw.rect(screen, WHITE, (25, 25, 250, 25), 2)

    screen.blit(font.render(f"HP: {max(0, player_hp)}", True, WHITE), (25, 58))
    screen.blit(font.render(f"SCORE: {score}", True, CYAN), (25, 95))
    screen.blit(font.render(f"ROBOTS: {len(robots)}", True, PINK), (25, 130))

    screen.blit(
        font.render("WASD = MOVE | LEFT CLICK = SWORD", True, WHITE),
        (WIDTH - 440, 25)
    )
    screen.blit(
        font.render("RIGHT CLICK = GUN", True, CYAN),
        (WIDTH - 310, 58)
    )

    # DAMAGE EFFECT
    if damage_flash > 0:
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill((255, 0, 0, 35))
        screen.blit(overlay, (0, 0))

    # GAME OVER
    if game_over:
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 190))
        screen.blit(overlay, (0, 0))

        title = big_font.render("YOU DIED", True, RED)
        restart = font.render("PRESS R TO RESTART", True, WHITE)
        final_score = font.render(f"FINAL SCORE: {score}", True, CYAN)

        screen.blit(title, title.get_rect(center=(WIDTH // 2, 280)))
        screen.blit(final_score, final_score.get_rect(center=(WIDTH // 2, 360)))
        screen.blit(restart, restart.get_rect(center=(WIDTH // 2, 420)))

    pygame.display.flip()

pygame.quit()
