import pygame
from random import randint, uniform

pygame.init()

# ===== CẤU HÌNH =====
CELL_SIZE = 64          # Kích thước mỗi ô (64x64 pixel)
GRID_SIZE = 10          # Số ô ngang/dọc
SCREEN_SIZE = CELL_SIZE * GRID_SIZE

screen = pygame.display.set_mode((SCREEN_SIZE, SCREEN_SIZE))
pygame.display.set_caption("Game rắn săn mồi")

clock = pygame.time.Clock()

# ===== HÀM LOAD VÀ CẮT ẢNH =====
def load_and_crop(path):
    """Load ảnh PNG, cắt viền trong suốt, scale về CELL_SIZE x CELL_SIZE"""
    img = pygame.image.load(path).convert_alpha()
    rect = img.get_bounding_rect()
    img = img.subsurface(rect)
    img = pygame.transform.scale(img, (CELL_SIZE, CELL_SIZE))
    return img

# ===== LOAD IMAGE =====
background = pygame.image.load("grass.png").convert()
background = pygame.transform.scale(background, (SCREEN_SIZE, SCREEN_SIZE))

head_img = load_and_crop("snake.png")
body_img = load_and_crop("snake_body.png")
apple_img = load_and_crop("apple.png")

# ===== MÀU SẮC =====
WHITE = (255,255,255)
YELLOW = (255,255,0)

font = pygame.font.SysFont("sans", 30)

# ===== TRẠNG THÁI GAME =====
snakes = [[5,5]]       # Danh sách các ô rắn đang chiếm
direction = "right"    # Hướng di chuyển hiện tại
score = 0
pausing = False         # True khi game over
running = True

# ===== PARTICLE SYSTEM =====
particles = []  # danh sách hạt khi ăn táo

def create_particles(pos):
    """Tạo các hạt vàng khi ăn táo"""
    for _ in range(15):
        particles.append({
            'x': pos[0],
            'y': pos[1],
            'vx': uniform(-2,2),   # vận tốc x
            'vy': uniform(-2,2),   # vận tốc y
            'life': randint(15,25), # tuổi thọ
            'radius': randint(2,5)  # bán kính
        })

def update_particles():
    """Cập nhật vị trí, tuổi thọ và vẽ particle"""
    for p in particles[:]:
        p['x'] += p['vx']
        p['y'] += p['vy']
        p['life'] -= 1
        if p['life'] <= 0:
            particles.remove(p)
        else:
            pygame.draw.circle(screen, YELLOW, (int(p['x']), int(p['y'])), p['radius'])

# ===== HÀM ĐẶT TÁO =====
def place_apple():
    """Đặt táo ở ô trống, không chồng lên thân rắn"""
    empty_cells = [[x, y] for x in range(GRID_SIZE) for y in range(GRID_SIZE) if [x, y] not in snakes]
    if not empty_cells:
        return None  # Rắn chiếm hết map
    return empty_cells[randint(0, len(empty_cells)-1)]

# ===== TẠO TÁO ĐẦU TIÊN =====
apple = place_apple()

# ===== GAME LOOP =====
while running:
    clock.tick(8)  # FPS = tốc độ game, tăng = rắn nhanh hơn

    # ===== VẼ BACKGROUND =====
    screen.blit(background, (0,0))

    # ===== VẼ GRID (tùy chọn) =====
    for x in range(0, SCREEN_SIZE, CELL_SIZE):
        pygame.draw.line(screen, (40,40,40), (x,0), (x,SCREEN_SIZE))
    for y in range(0, SCREEN_SIZE, CELL_SIZE):
        pygame.draw.line(screen, (40,40,40), (0,y), (SCREEN_SIZE,y))

    # ===== VẼ TÁO =====
    if apple:
        screen.blit(apple_img, (apple[0]*CELL_SIZE, apple[1]*CELL_SIZE))

    # ===== VẼ RẮN =====
    for i, (x, y) in enumerate(snakes):
        if i == len(snakes)-1:  # đầu rắn
            if direction == "right":
                img = head_img
            elif direction == "left":
                img = head_img
            elif direction == "up":
                img = head_img
            else:
                img = head_img
        else:                     # thân rắn
            img = body_img
        screen.blit(img, (x*CELL_SIZE, y*CELL_SIZE))

    # ===== ĂN TÁO =====
    if apple and snakes[-1] == apple:
        snakes.insert(0, snakes[0])  # tăng chiều dài
        apple = place_apple()         # tạo táo mới an toàn
        score += 1
        # tạo particle vàng ở đầu rắn
        hx = snakes[-1][0]*CELL_SIZE + CELL_SIZE//2
        hy = snakes[-1][1]*CELL_SIZE + CELL_SIZE//2
        create_particles((hx, hy))

    # ===== CẬP NHẬT PARTICLE =====
    update_particles()

    # ===== DI CHUYỂN =====
    if not pausing:
        x, y = snakes[-1]
        if direction == "right":
            new_head = [x+1, y]
        elif direction == "left":
            new_head = [x-1, y]
        elif direction == "up":
            new_head = [x, y-1]
        else:
            new_head = [x, y+1]
        snakes.append(new_head)
        snakes.pop(0)

    # ===== VA CHẠM TƯỜNG HOẶC THÂN =====
    if (snakes[-1][0] < 0 or snakes[-1][0] >= GRID_SIZE or
        snakes[-1][1] < 0 or snakes[-1][1] >= GRID_SIZE or
        snakes[-1] in snakes[:-1]):
        pausing = True

    # ===== GAME OVER =====
    if pausing:
        text1 = font.render("GAME OVER", True, WHITE)
        text2 = font.render("Score: " + str(score), True, WHITE)
        text3 = font.render("Press SPACE to restart", True, WHITE)

        # canh giữa màn hình
        rect1 = text1.get_rect(center=(SCREEN_SIZE//2, SCREEN_SIZE//2 - 50))
        rect2 = text2.get_rect(center=(SCREEN_SIZE//2, SCREEN_SIZE//2))
        rect3 = text3.get_rect(center=(SCREEN_SIZE//2, SCREEN_SIZE//2 + 50))

        screen.blit(text1, rect1)
        screen.blit(text2, rect2)
        screen.blit(text3, rect3)

    # ===== HIỂN THỊ SCORE =====
    score_text = font.render("Score: " + str(score), True, WHITE)
    screen.blit(score_text, (10, 10))

    # ===== XỬ LÝ INPUT =====
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_UP and direction != "down":
                direction = "up"
            elif event.key == pygame.K_DOWN and direction != "up":
                direction = "down"
            elif event.key == pygame.K_LEFT and direction != "right":
                direction = "left"
            elif event.key == pygame.K_RIGHT and direction != "left":
                direction = "right"
            elif event.key == pygame.K_SPACE and pausing:
                # Reset game
                snakes = [[5,5]]
                direction = "right"
                apple = place_apple()
                score = 0
                pausing = False
                particles.clear()

    pygame.display.flip()

pygame.quit()