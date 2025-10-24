# maze_game.py
import pygame, random, sys
from blink_detector import BlinkDetector

pygame.init()
WIDTH, HEIGHT = 800, 600
CELL_SIZE = 40
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Don't Blink!")
clock = pygame.time.Clock()

# Colors
BLACK, WHITE, RED, GREEN, BLUE, GOLD = (0,0,0), (255,255,255), (255,0,0), (0,255,0), (0,0,255), (255,215,0)

# Maze map (1=wall, 0=path)
maze = [
    [1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1],
    [1,0,0,0,0,0,0,1,0,0,0,1,0,0,0,0,0,0,0,1],
    [1,0,1,1,1,1,0,1,0,1,0,1,0,1,1,1,1,1,0,1],
    [1,0,0,0,0,1,0,1,0,1,0,0,0,1,0,0,0,1,0,1],
    [1,1,1,1,0,1,0,1,0,1,1,1,0,1,0,1,0,1,0,1],
    [1,0,0,1,0,0,0,0,0,0,0,1,0,1,0,1,0,0,0,1],
    [1,0,1,1,1,1,1,1,1,1,0,1,0,1,0,1,1,1,0,1],
    [1,0,0,0,0,0,0,0,0,1,0,0,0,1,0,0,0,0,0,1],
    [1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1]
]

rows, cols = len(maze), len(maze[0])
player = [1, 1]
killer = [7, 18]
goal = [1, 18]  # Escape point

detector = BlinkDetector()

font = pygame.font.SysFont("Arial", 32)
big_font = pygame.font.SysFont("Arial", 64)

def get_random_free_cell():
    while True:
        r = random.randint(0, rows-1)
        c = random.randint(0, cols-1)
        if maze[r][c] == 0:
            return [r, c]

def draw_maze():
    for r in range(rows):
        for c in range(cols):
            rect = pygame.Rect(c*CELL_SIZE, r*CELL_SIZE, CELL_SIZE, CELL_SIZE)
            color = BLACK if maze[r][c] == 1 else WHITE
            pygame.draw.rect(screen, color, rect)
    # Draw goal
    pygame.draw.rect(screen, GOLD, (goal[1]*CELL_SIZE, goal[0]*CELL_SIZE, CELL_SIZE, CELL_SIZE))

def draw_entities():
    pygame.draw.rect(screen, GREEN, (player[1]*CELL_SIZE, player[0]*CELL_SIZE, CELL_SIZE, CELL_SIZE))
    pygame.draw.rect(screen, RED, (killer[1]*CELL_SIZE, killer[0]*CELL_SIZE, CELL_SIZE, CELL_SIZE))

def move_killer():
    # Simple chase logic
    if killer[0] < player[0] and maze[killer[0]+1][killer[1]] == 0:
        killer[0] += 1
    elif killer[0] > player[0] and maze[killer[0]-1][killer[1]] == 0:
        killer[0] -= 1
    elif killer[1] < player[1] and maze[killer[0]][killer[1]+1] == 0:
        killer[1] += 1
    elif killer[1] > player[1] and maze[killer[0]][killer[1]-1] == 0:
        killer[1] -= 1

def handle_input():
    keys = pygame.key.get_pressed()
    r, c = player
    if keys[pygame.K_UP]    and maze[r-1][c] == 0: player[0] -= 1
    if keys[pygame.K_DOWN]  and maze[r+1][c] == 0: player[0] += 1
    if keys[pygame.K_LEFT]  and maze[r][c-1] == 0: player[1] -= 1
    if keys[pygame.K_RIGHT] and maze[r][c+1] == 0: player[1] += 1

def teleport_on_blink():
    if detector.get_blink():
        print("Blink detected! Teleporting player...")
        player[:] = get_random_free_cell()

def show_message(text, color):
    msg = big_font.render(text, True, color)
    rect = msg.get_rect(center=(WIDTH//2, HEIGHT//2))
    screen.blit(msg, rect)
    pygame.display.flip()
    pygame.time.wait(3000)

try:
    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

        handle_input()
        teleport_on_blink()
        move_killer()

        if player == killer:
            show_message("GAME OVER!", RED)
            break

        if player == goal:
            show_message("YOU ESCAPED!", GOLD)
            break

        screen.fill(BLACK)
        draw_maze()
        draw_entities()
        pygame.display.flip()
        clock.tick(10)

except KeyboardInterrupt:
    pass
finally:
    detector.stop()
    pygame.quit()
