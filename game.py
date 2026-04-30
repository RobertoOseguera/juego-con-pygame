import pygame
import random
import time
import math
import sys

# Colores
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
RED = (255, 50, 50)
GREEN = (50, 205, 50)
DARK_GREEN = (10, 120, 10)
YELLOW = (255, 235, 59)
CYAN = (66, 244, 255)
ORANGE = (255, 165, 0)
DARK_GRAY = (40, 40, 40)
DARK_RED = (150, 0, 0)
BROWN = (139, 69, 19)

WIDTH = 1024
HEIGHT = 768
TITLE = "Western Shooter"

MAPS = [
    {"name": "Pradera", "bg": "pradera", "color": (34, 139, 34), "goal": 150, "spawn_rate": 1.2},
    {"name": "Desierto", "bg": "desierto", "color": (210, 180, 140), "goal": 250, "spawn_rate": 1.0},
    {"name": "Nieve", "bg": "nieve", "color": (176, 196, 222), "goal": 400, "spawn_rate": 0.9},
    {"name": "Pantano", "bg": "pantano", "color": (47, 79, 47), "goal": 550, "spawn_rate": 0.8},
    {"name": "Cañón", "bg": "canon", "color": (139, 69, 19), "goal": 700, "spawn_rate": 0.75},
    {"name": "Fortaleza", "bg": "fortaleza", "color": (105, 105, 105), "goal": 900, "spawn_rate": 0.7},
]

current_map_index = 0
score = 0
game_state = "playing"  # playing, game_over, win

power_ready = True
power_active = False
power_duration = 8.0
power_used_time = 0
power_cooldown = 12.0

frame_count = 0
spawn_timer = 0.0

sounds_enabled = True
music_enabled = True


# Helpers de sonido y recursos

def safe_play_sound(name):
    if not sounds_enabled:
        return
    try:
        getattr(sounds, name).play()
    except Exception:
        pass


def safe_play_music(name):
    if not music_enabled:
        return
    try:
        music.play(name)
    except Exception:
        pass


def safe_stop_music():
    try:
        music.stop()
    except Exception:
        pass


def safe_blit(name, position):
    try:
        screen.blit(name, position)
    except Exception:
        pass


# Entidades del juego

class Bullet:
    def __init__(self, x, y, dx, dy, speed, color, damage, is_enemy=False):
        self.x = x
        self.y = y
        self.dx = dx
        self.dy = dy
        self.speed = speed
        self.color = color
        self.damage = damage
        self.is_enemy = is_enemy
        self.alive = True
        self.trail = []

    def update(self):
        self.trail.append((self.x, self.y))
        if len(self.trail) > 10:
            self.trail.pop(0)
        self.x += self.dx * self.speed
        self.y += self.dy * self.speed
        if self.is_off_screen():
            self.alive = False

    def is_off_screen(self):
        return self.x < -20 or self.x > WIDTH + 20 or self.y < -20 or self.y > HEIGHT + 20

    def draw(self):
        for i, pos in enumerate(self.trail):
            alpha = int(120 * i / max(len(self.trail), 1))
            pygame.draw.circle(screen.surface, self.color, (int(pos[0]), int(pos[1])), 2)
        radius = 4 if not self.is_enemy else 3
        pygame.draw.circle(screen.surface, self.color, (int(self.x), int(self.y)), radius)


class Enemy:
    def __init__(self, x, y, enemy_type="basic"):
        self.x = x
        self.y = y
        self.type = enemy_type
        self.speed = 2.0
        self.health = 2
        self.max_health = 2
        self.damage = 12
        self.points = 10
        self.color = (200, 50, 50)
        self.shoot_timer = 0.0
        self.alive = True
        self._configure_type()

    def _configure_type(self):
        if self.type == "fast":
            self.speed = 4.0
            self.health = 1
            self.max_health = 1
            self.points = 18
            self.color = (255, 130, 0)
        elif self.type == "tank":
            self.speed = 1.2
            self.health = 5
            self.max_health = 5
            self.points = 35
            self.color = (140, 20, 20)
        elif self.type == "shooter":
            self.speed = 1.6
            self.health = 3
            self.max_health = 3
            self.points = 26
            self.color = (160, 40, 160)
        elif self.type == "assassin":
            self.speed = 3.5
            self.health = 1
            self.max_health = 1
            self.points = 40
            self.color = (180, 0, 180)

    def update(self, player, dt):
        if not self.alive:
            return []
        bullets = []
        dx = player.x - self.x
        dy = player.y - self.y
        distance = max(1, math.hypot(dx, dy))
        if self.type == "shooter" and distance < 400:
            self.shoot_timer += dt
            if self.shoot_timer > 1.8:
                self.shoot_timer = 0.0
                direction = (dx / distance, dy / distance)
                bullets.append(Bullet(self.x, self.y, direction[0], direction[1], 10, RED, 8, is_enemy=True))
        else:
            self.x += dx / distance * self.speed
            self.y += dy / distance * self.speed

        if self.y > HEIGHT + 60 or self.x < -60 or self.x > WIDTH + 60:
            self.alive = False

        return bullets

    def take_damage(self, damage):
        self.health -= damage
        if self.health <= 0:
            self.alive = False
            return self.points
        return 0

    def draw(self):
        body_width = 32
        body_height = 42
        pygame.draw.rect(screen.surface, self.color, (int(self.x - body_width / 2), int(self.y - body_height / 2), body_width, body_height), border_radius=8)
        pygame.draw.rect(screen.surface, BLACK, (int(self.x - body_width / 2), int(self.y - body_height / 2) - 10, body_width, 6), border_radius=3)
        health_ratio = self.health / max(self.max_health, 1)
        pygame.draw.rect(screen.surface, DARK_GREEN, (int(self.x - body_width / 2), int(self.y - body_height / 2) - 18, int(body_width * health_ratio), 5))


class PowerUp:
    def __init__(self, x, y, kind):
        self.x = x
        self.y = y
        self.kind = kind
        self.speed = 2.0
        self.alive = True
        self.color = CYAN if kind == "ammo" else GREEN if kind == "health" else YELLOW

    def update(self):
        self.y += self.speed
        if self.y > HEIGHT + 30:
            self.alive = False

    def draw(self):
        pygame.draw.circle(screen.surface, self.color, (int(self.x), int(self.y)), 12)
        pygame.draw.circle(screen.surface, WHITE, (int(self.x), int(self.y)), 6)

    def apply(self, player):
        if self.kind == "ammo":
            player.ammo = min(player.max_ammo, player.ammo + 12)
            safe_play_sound("pickup")
        elif self.kind == "health":
            player.health = min(player.max_health, player.health + 25)
            safe_play_sound("pickup")
        elif self.kind == "power":
            global power_ready
            power_ready = True
            safe_play_sound("pickup")
        self.alive = False


class Player:
    def __init__(self):
        self.x = WIDTH / 2
        self.y = HEIGHT - 120
        self.speed = 6
        self.health = 100
        self.max_health = 100
        self.ammo = 12
        self.max_ammo = 12
        self.reloading = False
        self.reload_start = 0.0
        self.reload_time = 1.5
        self.shoot_delay = 0.12
        self.last_shot = 0.0
        self.radius = 20
        self.color = BROWN
        self.invincible = False
        self.invincible_end = 0.0

    def move(self):
        dx = 0
        dy = 0
        if keyboard.w or keyboard.up:
            dy -= 1
        if keyboard.s or keyboard.down:
            dy += 1
        if keyboard.a or keyboard.left:
            dx -= 1
        if keyboard.d or keyboard.right:
            dx += 1
        if dx != 0 or dy != 0:
            length = math.hypot(dx, dy)
            dx /= length
            dy /= length
        self.x += dx * self.speed
        self.y += dy * self.speed
        self.x = max(30, min(WIDTH - 30, self.x))
        self.y = max(50, min(HEIGHT - 50, self.y))

    def update(self):
        if self.reloading and time.time() - self.reload_start >= self.reload_time:
            self.ammo = self.max_ammo
            self.reloading = False
            safe_play_sound("reload")
        if self.invincible and time.time() > self.invincible_end:
            self.invincible = False

    def draw(self):
        if self.invincible and int(time.time() * 15) % 2 == 0:
            pass
        else:
            pygame.draw.circle(screen.surface, self.color, (int(self.x), int(self.y)), self.radius)
            pygame.draw.rect(screen.surface, BLACK, (int(self.x - 18), int(self.y - 8), 36, 20), border_radius=8)
            pygame.draw.circle(screen.surface, WHITE, (int(self.x - 8), int(self.y - 8)), 6)
            pygame.draw.circle(screen.surface, WHITE, (int(self.x + 8), int(self.y - 8)), 6)
            pygame.draw.rect(screen.surface, DARK_GRAY, (int(self.x + 18), int(self.y - 2), 24, 8), border_radius=4)

    def can_shoot(self):
        return not self.reloading and self.ammo > 0 and time.time() - self.last_shot >= self.shoot_delay

    def shoot(self):
        if not self.can_shoot():
            return None
        self.last_shot = time.time()
        self.ammo -= 1
        safe_play_sound("shoot")
        direction = (0, -1)
        return Bullet(self.x, self.y - 30, direction[0], direction[1], 18, YELLOW, 12)

    def reload(self):
        if not self.reloading and self.ammo < self.max_ammo:
            self.reloading = True
            self.reload_start = time.time()
            safe_play_sound("reload")

    def take_damage(self, damage):
        if self.invincible:
            return
        self.health -= damage
        self.invincible = True
        self.invincible_end = time.time() + 1.0
        safe_play_sound("hit")
        if self.health <= 0:
            self.health = 0


player = Player()

bullets = []
enemy_bullets = []
enemies = []
powerups = []


def spawn_enemy():
    enemy_types = ["basic", "fast", "tank", "shooter"]
    enemy_map = MAPS[current_map_index]
    weights = [50, 25, 15, 10]
    kind = random.choices(enemy_types, weights)[0]
    x = random.randint(50, WIDTH - 50)
    y = random.randint(-120, -40)
    enemy = Enemy(x, y, kind)
    enemies.append(enemy)


def spawn_powerup():
    kind = random.choice(["ammo", "health", "power"])
    x = random.randint(60, WIDTH - 60)
    y = -30
    powerups.append(PowerUp(x, y, kind))


def change_map(next_index=None):
    global current_map_index, spawn_timer, power_ready, power_active, power_used_time
    if next_index is None:
        next_index = min(current_map_index + 1, len(MAPS) - 1)
    current_map_index = next_index
    spawn_timer = 0.0
    power_ready = True
    power_active = False
    power_used_time = 0
    safe_play_sound("level_up")
    add_floating_text(WIDTH / 2, HEIGHT / 2, f"{MAPS[current_map_index]['name']}", YELLOW, 48)


def add_floating_text(x, y, text, color, size=24):
    floating_texts.append({"x": x, "y": y, "text": text, "color": color, "size": size, "timer": 60})


floating_texts = []


def update_floating_texts():
    for fx in floating_texts[:]:
        fx["y"] -= 0.6
        fx["timer"] -= 1
        if fx["timer"] <= 0:
            floating_texts.remove(fx)


def draw_floating_texts():
    for fx in floating_texts:
        screen.draw.text(fx["text"], center=(fx["x"], fx["y"]), fontsize=fx["size"], color=fx["color"])


# Inicio de música
try:
    safe_play_music("background")
except Exception:
    pass


def update(dt):
    global frame_count, spawn_timer, game_state, power_active, power_used_time, score
    if game_state != "playing":
        return

    frame_count += 1
    spawn_timer += dt

    player.move()
    player.update()

    if spawn_timer >= MAPS[current_map_index]["spawn_rate"]:
        spawn_enemy()
        spawn_timer = 0.0

    if random.random() < 0.001:
        spawn_powerup()

    for bullet in bullets[:]:
        bullet.update()
        if not bullet.alive:
            bullets.remove(bullet)

    for bullet in enemy_bullets[:]:
        bullet.update()
        if not bullet.alive:
            enemy_bullets.remove(bullet)
        elif math.hypot(bullet.x - player.x, bullet.y - player.y) < 20:
            player.take_damage(bullet.damage)
            bullet.alive = False
            enemy_bullets.remove(bullet)

    if power_active and time.time() - power_used_time > power_duration:
        power_active = False

    for enemy in enemies[:]:
        spawned = enemy.update(player, dt)
        for b in spawned:
            enemy_bullets.append(b)
        if not enemy.alive:
            score += enemy.points
            player.take_damage(0)
            enemies.remove(enemy)
            if random.random() < 0.15:
                spawn_powerup()
            continue

        for bullet in bullets[:]:
            if bullet.alive and math.hypot(bullet.x - enemy.x, bullet.y - enemy.y) < 20 and not bullet.is_enemy:
                points = enemy.take_damage(bullet.damage)
                if points > 0:
                    score += points
                    add_floating_text(enemy.x, enemy.y, f"+{points}", YELLOW, 20)
                bullet.alive = False
                bullets.remove(bullet)

        if math.hypot(enemy.x - player.x, enemy.y - player.y) < 35 and not player.invincible:
            player.take_damage(enemy.damage)
            enemy.alive = False

    for powerup in powerups[:]:
        powerup.update()
        if not powerup.alive:
            powerups.remove(powerup)
            continue
        if math.hypot(powerup.x - player.x, powerup.y - player.y) < 30:
            powerup.apply(player)
            powerups.remove(powerup)

    if score >= MAPS[current_map_index]["goal"] and current_map_index < len(MAPS) - 1:
        change_map()

    if player.health <= 0:
        game_state = "dead_menu"
        safe_stop_music()
        safe_play_sound("game_over")

    if current_map_index == len(MAPS) - 1 and score >= MAPS[current_map_index]["goal"] + 150:
        game_state = "win"
        safe_stop_music()
        safe_play_sound("win")

    update_floating_texts()


def draw():
    screen.clear()
    map_data = MAPS[current_map_index]
    if map_data["bg"]:
        safe_blit(map_data["bg"], (0, 0))
    else:
        screen.fill(map_data["color"])

    if game_state == "dead_menu":
        screen.draw.text("TE MATARON", center=(WIDTH/2, HEIGHT/2 - 80), fontsize=80, color=RED)
        screen.draw.text(f"PUNTOS: {score}", center=(WIDTH/2, HEIGHT/2 - 20), fontsize=40, color=WHITE)
        screen.draw.text("Pulsa T para reintentar", center=(WIDTH/2, HEIGHT/2 + 40), fontsize=32, color=YELLOW)
        screen.draw.text("Pulsa ESC para salir", center=(WIDTH/2, HEIGHT/2 + 90), fontsize=32, color=WHITE)
        return
    if game_state == "win":
        screen.draw.text("¡VICTORIA!", center=(WIDTH/2, HEIGHT/2 - 60), fontsize=80, color=YELLOW)
        screen.draw.text(f"PUNTOS: {score}", center=(WIDTH/2, HEIGHT/2), fontsize=40, color=WHITE)
        screen.draw.text("Pulsa T para jugar de nuevo", center=(WIDTH/2, HEIGHT/2 + 60), fontsize=30, color=CYAN)
        return

    player.draw()
    for bullet in bullets:
        bullet.draw()
    for bullet in enemy_bullets:
        bullet.draw()
    for enemy in enemies:
        enemy.draw()
    for powerup in powerups:
        powerup.draw()

    bar_width = 260
    screen.draw.filled_rect(Rect(16, 16, bar_width, 24), DARK_RED)
    health_width = int(bar_width * (player.health / player.max_health))
    screen.draw.filled_rect(Rect(16, 16, health_width, 24), GREEN)
    screen.draw.text(f"VIDA: {player.health}/{player.max_health}", (20, 18), fontsize=22, color=WHITE)
    screen.draw.text(f"BALAS: {player.ammo}/{player.max_ammo}", (20, 46), fontsize=22, color=WHITE)
    screen.draw.text(f"MAPA: {map_data['name']} ({current_map_index + 1}/{len(MAPS)})", (WIDTH - 300, 18), fontsize=24, color=WHITE)
    screen.draw.text(f"PUNTOS: {score}", (WIDTH - 300, 46), fontsize=24, color=YELLOW)
    status = "PODER LISTO (G)" if power_ready else f"PODER EN {max(0, int(power_cooldown - (time.time() - power_used_time)))}s"
    screen.draw.text(status, (WIDTH - 300, 74), fontsize=24, color=CYAN if power_ready else ORANGE)
    screen.draw.text("WASD mover | F disparar | R recargar | G poder | T reiniciar", (WIDTH/2, HEIGHT - 30), fontsize=22, color=WHITE)
    draw_floating_texts()


def on_key_down(key):
    global power_ready, power_active, power_used_time, game_state, score
    if game_state != "playing":
        if key == keys.T:
            restart_game()
        elif key == keys.ESCAPE:
            sys.exit()
        return
    if key == keys.SPACE or key == keys.F:
        bullet = player.shoot()
        if bullet:
            bullets.append(bullet)
    if key == keys.R:
        player.reload()
    if key == keys.G and power_ready:
        power_active = True
        power_ready = False
        power_used_time = time.time()
        safe_play_sound("power_up")
    if key == keys.T and game_state == "playing":
        restart_game()


def restart_game():
    global current_map_index, score, game_state, power_ready, power_active, power_used_time, spawn_timer
    current_map_index = 0
    score = 0
    game_state = "playing"
    power_ready = True
    power_active = False
    power_used_time = 0
    spawn_timer = 0.0
    player.__init__()
    bullets.clear()
    enemy_bullets.clear()
    enemies.clear()
    powerups.clear()
    floating_texts.clear()
    safe_play_music("background")

