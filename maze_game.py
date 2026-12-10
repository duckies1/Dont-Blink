# maze_game.py
import pygame, random, sys
from blink_detector import BlinkDetector
import heapq
import time

pygame.init()
WIDTH, HEIGHT = 1000, 600
CELL_SIZE = 30
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Don't Blink!")
clock = pygame.time.Clock()

# Colors
BLACK, WHITE, RED, GREEN, BLUE, GOLD = (0,0,0), (255,255,255), (255,0,0), (0,255,0), (0,0,255), (255,215,0)

# Maze map (1=wall, 0=path)
maze = [
    [1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1],
    [1,0,0,0,0,0,0,1,0,0,0,1,0,0,1,0,0,0,0,0,1,0,0,0,1,0,0,0,0,1],
    [1,0,1,1,1,0,0,1,0,1,0,1,0,1,1,0,1,1,0,0,1,0,1,0,1,0,1,1,0,1],
    [1,0,0,0,0,1,0,1,0,1,0,0,0,0,0,0,0,1,0,0,0,1,0,1,0,0,0,1,0,1],
    [1,1,1,0,0,1,0,1,0,1,1,1,0,1,0,1,0,1,0,1,0,1,0,1,0,1,0,1,0,1],
    [1,0,0,0,0,0,0,0,0,0,0,1,0,1,0,1,0,0,0,1,0,0,0,0,0,1,0,1,0,1],
    [1,0,1,1,1,1,1,0,1,1,0,1,0,1,0,1,1,1,1,1,1,1,0,1,0,1,0,1,0,1],
    [1,0,0,0,0,0,0,0,0,1,0,0,0,1,0,0,0,1,0,0,0,0,0,1,0,0,0,1,0,1],
    [1,1,1,0,1,1,1,1,1,1,1,0,1,1,1,1,1,1,1,1,1,1,1,1,1,0,1,1,0,1],
    [1,0,0,0,0,0,0,0,0,1,0,0,0,0,0,1,0,0,0,0,0,0,0,1,0,0,0,1,0,1],
    [1,0,1,1,1,1,1,1,0,1,0,1,0,1,0,1,1,1,0,1,1,1,0,1,0,1,0,1,0,1],
    [1,0,0,0,0,0,0,1,0,1,0,0,0,1,0,0,0,1,0,1,0,1,0,1,0,0,0,0,0,1],
    [1,1,1,1,1,1,0,1,0,1,1,1,0,1,1,1,0,1,0,1,0,1,1,1,1,1,0,1,0,1],
    [1,0,0,0,0,1,0,1,0,0,0,0,0,0,0,1,0,0,0,1,0,1,0,0,0,0,0,1,0,1],
    [1,0,1,1,0,1,0,1,1,1,1,1,1,1,0,0,1,1,0,1,0,1,1,1,0,1,1,1,0,1],
    [1,0,0,1,0,1,0,0,0,0,0,1,0,0,0,1,0,0,0,1,0,0,0,0,0,1,0,1,0,1],
    [1,1,0,1,0,1,1,1,1,1,0,1,1,1,0,1,1,1,0,1,1,1,0,1,1,1,0,1,0,1],
    [1,0,0,0,0,0,0,0,0,1,0,0,0,1,0,0,0,1,0,0,0,0,0,1,0,0,0,1,0,1],
    [1,0,1,1,1,1,1,1,0,1,1,1,0,1,0,1,1,1,1,1,1,1,0,1,0,1,1,1,0,1],
    [1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1]
]



rows, cols = len(maze), len(maze[0])
player = [1, 1]
killer = [18, 18]
goal = [18, 28]  # Escape point

detector = BlinkDetector()

time.sleep(15)  # Allow camera to initialize

font = pygame.font.SysFont("Arial", 32)
big_font = pygame.font.SysFont("Arial", 64)

def get_random_free_cell():
    while True:
        r = random.randint(0, rows-1)
        c = random.randint(0, cols-1)
        if maze[r][c] == 0:
            return [r, c]

GHOST_INTERVAL = 2.0  # seconds before the ghost moves

def move_ghost():
    """Pick where the next blink will send the player."""
    global ghost, ghost_moved_at
    ghost = get_random_free_cell()
    while ghost == player:
        ghost = get_random_free_cell()
    ghost_moved_at = time.time()

def update_ghost():
    if time.time() - ghost_moved_at >= GHOST_INTERVAL:
        move_ghost()

def draw_ghost():
    surface = pygame.Surface((CELL_SIZE, CELL_SIZE), pygame.SRCALPHA)
    surface.fill((*GREEN, 80))
    pygame.draw.rect(surface, (*GREEN, 180), surface.get_rect(), 2)
    screen.blit(surface, (ghost[1]*CELL_SIZE, ghost[0]*CELL_SIZE))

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

def heuristic(a, b):
    # Manhattan distance
    return abs(a[0] - b[0]) + abs(a[1] - b[1])


def astar(maze, start, goal):
    """A* pathfinding algorithm on a grid maze."""
    rows, cols = len(maze), len(maze[0])
    open_set = []
    heapq.heappush(open_set, (0, start))
    came_from = {}
    g_score = {start: 0}
    f_score = {start: heuristic(start, goal)}

    while open_set:
        _, current = heapq.heappop(open_set)

        if current == goal:
            # Reconstruct path
            path = []
            while current in came_from:
                path.append(current)
                current = came_from[current]
            path.reverse()
            return path

        r, c = current
        for dr, dc in [(1,0), (-1,0), (0,1), (0,-1)]:
            nr, nc = r + dr, c + dc
            if 0 <= nr < rows and 0 <= nc < cols and maze[nr][nc] == 0:
                neighbor = (nr, nc)
                tentative_g = g_score[current] + 1
                if tentative_g < g_score.get(neighbor, float('inf')):
                    came_from[neighbor] = current
                    g_score[neighbor] = tentative_g
                    f_score[neighbor] = tentative_g + heuristic(neighbor, goal)
                    if neighbor not in [n for _, n in open_set]:
                        heapq.heappush(open_set, (f_score[neighbor], neighbor))

    return []  # No path found

path_cache = []
path_update_interval = 10  # frames between path recalculations
frame_count = 0

def move_killer():
    global path_cache, frame_count
    frame_count += 1

    # Update path every N frames or when no path exists
    if frame_count % path_update_interval == 0 or not path_cache:
        path_cache = astar(maze, tuple(killer), tuple(player))

        # If the path includes current position, skip it
        if path_cache and path_cache[0] == tuple(killer):
            path_cache = path_cache[1:]

    if path_cache:
        next_step = path_cache.pop(0)
        killer[0], killer[1] = next_step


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
        player[:] = ghost
        move_ghost()
        # global path_cache  # Reset killer’s path
        # path_cache.clear()

def show_message(text, color):
    msg = big_font.render(text, True, color)
    rect = msg.get_rect(center=(WIDTH//2, HEIGHT//2))
    screen.blit(msg, rect)
    pygame.display.flip()
    pygame.time.wait(3000)

move_ghost()

try:
    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

        handle_input()
        update_ghost()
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
        draw_ghost()
        draw_entities()
        pygame.display.flip()
        clock.tick(10)

except KeyboardInterrupt:
    pass
finally:
    detector.stop()
    pygame.quit()
