import pygame
import sys
import random
import collections
import os

# ==========================================
# 1. CONSTANTS AND CONFIGURATION
# ==========================================
pygame.init()

# Screen and Grid Settings
TILE_SIZE = 32
COLS = 25
ROWS = 21
UI_HEIGHT = 60
SCREEN_WIDTH = COLS * TILE_SIZE
SCREEN_HEIGHT = ROWS * TILE_SIZE + UI_HEIGHT
FPS = 60

# Colors (Pirate Theme)
COLOR_BG = (10, 20, 50)          # Dark Blue (Ocean/Night sky)
COLOR_PATH = (238, 200, 140)     # Sandy Yellow
COLOR_WALL = (90, 60, 40)        # Dark Brown (Stone/Wood)
COLOR_WALL_HIGHLIGHT = (120, 80, 50)
COLOR_GOLD = (255, 215, 0)       # Gold (Coins)
COLOR_GOLD_DARK = (200, 160, 0)
COLOR_PLAYER = (255, 200, 100)   # Pirate skin/tone
COLOR_BANDANA = (180, 20, 20)    # Dark Red (Bandana)
COLOR_ENEMY = (100, 20, 20)      # Dark Red/Brown (Enemy)
COLOR_ENEMY_EYE = (255, 255, 255)
COLOR_TEXT = (255, 255, 255)
COLOR_UI_BG = (20, 30, 60)

# Maze Layout (1 = Wall, 0 = Path)
# 25 columns x 21 rows
MAZE_LAYOUT = [
    "1111111111111111111111111",
    "1000000000010000000000001",
    "1011101110010011101110101",
    "1010000010010010000010101",
    "1010111010010010111010101",
    "1000001000000000100000101",
    "1111101011111110101111101",
    "1000000010000000100000001",
    "1011111010111110101111101",
    "1000001000000000101000001",
    "1111001011111110101011101",
    "1000000010000000100000001",
    "1011111010111110101111101",
    "1000001000000000101000001",
    "1111001011111110101011101",
    "1000000010000000100000001",
    "1011111010111110101111101",
    "1000001000000000100000001",
    "1011111111111111111111101",
    "1000000000000000000000001",
    "1111111111111111111111111"
]

# ==========================================
# 2. HELPER FUNCTIONS
# ==========================================
def load_sound(file_name):
    """Safely loads a sound file. Returns None if not found."""
    try:
        return pygame.mixer.Sound(file_name)
    except:
        return None

def get_walkable_tiles():
    """Returns a list of (row, col) tuples for all empty spaces."""
    tiles = []
    for r in range(ROWS):
        for c in range(COLS):
            if MAZE_LAYOUT[r][c] == '0':
                tiles.append((r, c))
    return tiles

# ==========================================
# 3. GAME CLASSES
# ==========================================
class Coin:
    def __init__(self, row, col):
        self.row = row
        self.col = col
        self.x = col * TILE_SIZE + TILE_SIZE // 2
        self.y = row * TILE_SIZE + TILE_SIZE // 2 + UI_HEIGHT
        self.rect = pygame.Rect(self.x - 6, self.y - 6, 12, 12)
        self.collected = False

    def draw(self, surface):
        if not self.collected:
            # Draw gold coin with a darker inner ring for pixel-art style
            pygame.draw.circle(surface, COLOR_GOLD, (self.x, self.y), 6)
            pygame.draw.circle(surface, COLOR_GOLD_DARK, (self.x, self.y), 3)

class Player:
    def __init__(self, row, col):
        self.grid_x = col
        self.grid_y = row
        self.x = col * TILE_SIZE
        self.y = row * TILE_SIZE + UI_HEIGHT
        self.rect = pygame.Rect(self.x + 4, self.y + 4, TILE_SIZE - 8, TILE_SIZE - 8)
        self.speed = 2
        self.direction = (0, 0)  # (dx, dy)
        self.next_direction = (0, 0)

    def update(self, maze):
        # Check if aligned to grid center to allow turning
        if self.x % TILE_SIZE == 0 and (self.y - UI_HEIGHT) % TILE_SIZE == 0:
            # Update grid coordinates
            self.grid_x = self.x // TILE_SIZE
            self.grid_y = (self.y - UI_HEIGHT) // TILE_SIZE
            
            # Try to change to next_direction if it's not a wall
            if self.next_direction != (0, 0):
                nx = self.grid_x + self.next_direction[0]
                ny = self.grid_y + self.next_direction[1]
                if 0 <= nx < COLS and 0 <= ny < ROWS and maze[ny][nx] == '0':
                    self.direction = self.next_direction

        # Move if current direction is valid
        if self.direction != (0, 0):
            nx = self.grid_x + self.direction[0]
            ny = self.grid_y + self.direction[1]
            if 0 <= nx < COLS and 0 <= ny < ROWS and maze[ny][nx] == '0':
                self.x += self.direction[0] * self.speed
                self.y += self.direction[1] * self.speed
                self.rect.x = self.x + 4
                self.rect.y = self.y + 4

    def draw(self, surface):
        # Draw Pirate Body
        pygame.draw.circle(surface, COLOR_PLAYER, (self.x + TILE_SIZE//2, self.y + TILE_SIZE//2), 12)
        # Draw Bandana
        pygame.draw.polygon(surface, COLOR_BANDANA, [
            (self.x + TILE_SIZE//2 - 10, self.y + TILE_SIZE//2 - 5),
            (self.x + TILE_SIZE//2 + 10, self.y + TILE_SIZE//2 - 5),
            (self.x + TILE_SIZE//2, self.y + TILE_SIZE//2 - 14)
        ])
        # Draw Eyepatch
        pygame.draw.circle(surface, (0, 0, 0), (self.x + TILE_SIZE//2 - 4, self.y + TILE_SIZE//2 + 2), 3)

class Enemy:
    def __init__(self, row, col, color):
        self.grid_x = col
        self.grid_y = row
        self.x = col * TILE_SIZE
        self.y = row * TILE_SIZE + UI_HEIGHT
        self.rect = pygame.Rect(self.x + 4, self.y + 4, TILE_SIZE - 8, TILE_SIZE - 8)
        self.base_speed = 1
        self.speed = self.base_speed
        self.color = color
        self.direction = (0, 0)

    def get_next_step_bfs(self, target_grid, maze):
        """Uses Breadth-First Search to find the shortest path to the player."""
        start = (self.grid_y, self.grid_x)
        goal = (target_grid[1], target_grid[0]) # (row, col)
        
        queue = collections.deque([(start, [])])
        visited = {start}
        
        while queue:
            (r, c), path = queue.popleft()
            if (r, c) == goal:
                if path:
                    return path[0] # Return the very first step
                return start
            
            for dr, dc in [(-1,0), (1,0), (0,-1), (0,1)]:
                nr, nc = r + dr, c + dc
                if 0 <= nr < ROWS and 0 <= nc < COLS and maze[nr][nc] == '0' and (nr, nc) not in visited:
                    visited.add((nr, nc))
                    queue.append(((nr, nc), path + [(nr, nc)]))
        return start

    def update(self, player_grid, maze):
        # Only recalculate path when aligned to grid
        if self.x % TILE_SIZE == 0 and (self.y - UI_HEIGHT) % TILE_SIZE == 0:
            self.grid_x = self.x // TILE_SIZE
            self.grid_y = (self.y - UI_HEIGHT) // TILE_SIZE
            
            next_step = self.get_next_step_bfs(player_grid, maze)
            dr = next_step[0] - self.grid_y
            dc = next_step[1] - self.grid_x
            self.direction = (dc, dr)

        # Move
        if self.direction != (0, 0):
            self.x += self.direction[0] * self.speed
            self.y += self.direction[1] * self.speed
            self.rect.x = self.x + 4
            self.rect.y = self.y + 4

    def draw(self, surface):
        # Draw Enemy Ghost/Pirate Body
        pygame.draw.circle(surface, self.color, (self.x + TILE_SIZE//2, self.y + TILE_SIZE//2), 12)
        # Draw angry eyes
        pygame.draw.circle(surface, COLOR_ENEMY_EYE, (self.x + TILE_SIZE//2 - 4, self.y + TILE_SIZE//2), 3)
        pygame.draw.circle(surface, COLOR_ENEMY_EYE, (self.x + TILE_SIZE//2 + 4, self.y + TILE_SIZE//2), 3)
        pygame.draw.circle(surface, (0, 0, 0), (self.x + TILE_SIZE//2 - 4, self.y + TILE_SIZE//2), 1)
        pygame.draw.circle(surface, (0, 0, 0), (self.x + TILE_SIZE//2 + 4, self.y + TILE_SIZE//2), 1)

# ==========================================
# 4. MAIN GAME CLASS
# ==========================================
class Game:
    def __init__(self):
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("Pirate Treasure Maze")
        self.clock = pygame.time.Clock()
        self.font_large = pygame.font.SysFont("Arial", 48, bold=True)
        self.font_med = pygame.font.SysFont("Arial", 28)
        self.font_small = pygame.font.SysFont("Arial", 20)
        
        # Load Sounds (Gracefully handles missing files)
        self.sound_coin = load_sound("coin.wav")
        self.sound_gameover = load_sound("gameover.wav")
        self.music_available = False
        if os.path.exists("bgm.mp3"):
            try:
                pygame.mixer.music.load("bgm.mp3")
                self.music_available = True
            except pygame.error:
                self.music_available = False

        self.high_score = self.load_high_score()
        self.reset_game()

    def load_high_score(self):
        try:
            with open("highscore.txt", "r") as f:
                return int(f.read())
        except:
            return 0

    def save_high_score(self):
        with open("highscore.txt", "w") as f:
            f.write(str(self.high_score))

    def reset_game(self):
        self.score = 0
        self.state = "playing" # playing, game_over
        
        # Initialize Player
        self.player = Player(9, 12) # Center-ish spawn; this tile is walkable
        
        # Initialize Enemies
        self.enemies = [
            Enemy(1, 1, (150, 30, 30)),
            Enemy(1, 23, (100, 50, 20)),
            Enemy(19, 1, (80, 20, 80)),
            Enemy(19, 23, (20, 80, 80))
        ]
        
        # Initialize Coins
        self.total_coins = 0
        self.collected_coins = 0
        self.coins = []
        self.spawn_initial_coins()
        
        # Start Music
        if self.music_available and not pygame.mixer.music.get_busy():
            pygame.mixer.music.play(-1)

    def spawn_initial_coins(self):
        walkable = get_walkable_tiles()
        # Remove spawn points so coins don't spawn on player/enemies
        exclude = [(9, 12), (1, 1), (1, 23), (19, 1), (19, 23)]
        valid_tiles = [t for t in walkable if t not in exclude]
        
        num_coins = min(50, len(valid_tiles)) # Cap at 50 coins for performance/fun
        chosen = random.sample(valid_tiles, num_coins)
        
        self.coins = [Coin(r, c) for r, c in chosen]
        self.total_coins = num_coins
        self.collected_coins = 0

    def respawn_coins(self):
        """Respawns the exact same amount of coins in random walkable locations."""
        walkable = get_walkable_tiles()
        
        # Exclude the tiles currently occupied by the player and enemies.
        # Calculate from pixel positions so this also works between grid centers.
        exclude = [
            ((self.player.y - UI_HEIGHT) // TILE_SIZE, self.player.x // TILE_SIZE)
        ]
        for e in self.enemies:
            exclude.append(((e.y - UI_HEIGHT) // TILE_SIZE, e.x // TILE_SIZE))
            
        valid_tiles = [t for t in walkable if t not in exclude]
        
        # Ensure we don't try to sample more than available
        num_to_spawn = min(self.total_coins, len(valid_tiles))
        chosen = random.sample(valid_tiles, num_to_spawn)
        
        self.coins = [Coin(r, c) for r, c in chosen]
        self.collected_coins = 0
        # Note: self.score is NOT reset here, fulfilling the endless requirement!

    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.save_high_score()
                pygame.quit()
                sys.exit()
                
            if event.type == pygame.KEYDOWN:
                if self.state == "playing":
                    if event.key in (pygame.K_UP, pygame.K_w):
                        self.player.next_direction = (0, -1)
                    elif event.key in (pygame.K_DOWN, pygame.K_s):
                        self.player.next_direction = (0, 1)
                    elif event.key in (pygame.K_LEFT, pygame.K_a):
                        self.player.next_direction = (-1, 0)
                    elif event.key in (pygame.K_RIGHT, pygame.K_d):
                        self.player.next_direction = (1, 0)
                        
            if event.type == pygame.MOUSEBUTTONDOWN and self.state == "game_over":
                # Check restart button click
                btn_rect = pygame.Rect(SCREEN_WIDTH//2 - 80, SCREEN_HEIGHT//2 + 40, 160, 50)
                if btn_rect.collidepoint(event.pos):
                    self.reset_game()

    def update(self):
        if self.state != "playing":
            return

        self.player.update(MAZE_LAYOUT)
        
        # Scale enemy speed based on score
        for enemy in self.enemies:
            # Increase enemy speed gradually, using whole pixels so grid alignment stays reliable.
            enemy.speed = min(enemy.base_speed + (self.score // 500), self.player.speed)
            enemy.update((self.player.grid_y, self.player.grid_x), MAZE_LAYOUT)
            
            # Collision with player
            if self.player.rect.colliderect(enemy.rect):
                self.state = "game_over"
                if self.sound_gameover: self.sound_gameover.play()
                if self.music_available:
                    pygame.mixer.music.stop()
                if self.score > self.high_score:
                    self.high_score = self.score
                    self.save_high_score()

        # Coin collection
        for coin in self.coins:
            if not coin.collected and self.player.rect.colliderect(coin.rect):
                coin.collected = True
                self.score += 10
                self.collected_coins += 1
                if self.sound_coin: self.sound_coin.play()
                
        # Check if all coins collected -> Respawn!
        if self.collected_coins >= self.total_coins:
            self.respawn_coins()

    def draw_maze(self):
        # Draw Background (Ocean)
        self.screen.fill(COLOR_BG)
        
        # Draw UI Background
        pygame.draw.rect(self.screen, COLOR_UI_BG, (0, 0, SCREEN_WIDTH, UI_HEIGHT))

        for r in range(ROWS):
            for c in range(COLS):
                x = c * TILE_SIZE
                y = r * TILE_SIZE + UI_HEIGHT
                
                if MAZE_LAYOUT[r][c] == '1':
                    # Draw Wall
                    pygame.draw.rect(self.screen, COLOR_WALL, (x, y, TILE_SIZE, TILE_SIZE))
                    # Draw inner highlight for 3D/stone effect
                    pygame.draw.rect(self.screen, COLOR_WALL_HIGHLIGHT, (x+2, y+2, TILE_SIZE-4, TILE_SIZE-4))
                    pygame.draw.rect(self.screen, COLOR_WALL, (x+4, y+4, TILE_SIZE-8, TILE_SIZE-8))
                else:
                    # Draw Path (Sand)
                    pygame.draw.rect(self.screen, COLOR_PATH, (x, y, TILE_SIZE, TILE_SIZE))

    def draw_ui(self):
        # Score
        score_text = self.font_med.render(f"Gold: {self.score}", True, COLOR_GOLD)
        self.screen.blit(score_text, (20, 15))
        
        # High Score
        hi_text = self.font_small.render(f"Best: {self.high_score}", True, COLOR_TEXT)
        self.screen.blit(hi_text, (SCREEN_WIDTH - hi_text.get_width() - 20, 20))

    def draw_game_over(self):
        # Dim background
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 180))
        self.screen.blit(overlay, (0, 0))

        # Text
        go_text = self.font_large.render("GAME OVER", True, COLOR_BANDANA)
        self.screen.blit(go_text, (SCREEN_WIDTH//2 - go_text.get_width()//2, SCREEN_HEIGHT//2 - 80))
        
        score_text = self.font_med.render(f"Final Score: {self.score}", True, COLOR_GOLD)
        self.screen.blit(score_text, (SCREEN_WIDTH//2 - score_text.get_width()//2, SCREEN_HEIGHT//2 - 20))
        
        hi_text = self.font_med.render(f"Highest Score: {self.high_score}", True, COLOR_TEXT)
        self.screen.blit(hi_text, (SCREEN_WIDTH//2 - hi_text.get_width()//2, SCREEN_HEIGHT//2 + 15))

        # Restart Button
        btn_rect = pygame.Rect(SCREEN_WIDTH//2 - 80, SCREEN_HEIGHT//2 + 60, 160, 50)
        pygame.draw.rect(self.screen, COLOR_GOLD, btn_rect, border_radius=10)
        pygame.draw.rect(self.screen, COLOR_GOLD_DARK, btn_rect, 4, border_radius=10)
        
        btn_text = self.font_med.render("RESTART", True, COLOR_BG)
        self.screen.blit(btn_text, (btn_rect.centerx - btn_text.get_width()//2, btn_rect.centery - btn_text.get_height()//2))

    def draw(self):
        self.draw_maze()
        
        for coin in self.coins:
            coin.draw(self.screen)
            
        for enemy in self.enemies:
            enemy.draw(self.screen)
            
        self.player.draw(self.screen)
        self.draw_ui()
        
        if self.state == "game_over":
            self.draw_game_over()
            
        pygame.display.flip()

    def run(self):
        while True:
            self.handle_events()
            self.update()
            self.draw()
            self.clock.tick(FPS)

# ==========================================
# 5. ENTRY POINT
# ==========================================
if __name__ == "__main__":
    game = Game()
    game.run()