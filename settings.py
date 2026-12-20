import pygame

pygame.init()

BASE_PORTRAIT = (450, 800)
BASE_LANDSCAPE = (800, 450)

info = pygame.display.Info()
screen_w, screen_h = info.current_w, info.current_h

if screen_w > 0 and screen_h > 0:
    if screen_w > screen_h:
        # ПК или телефон в горизонтальном режиме
        if screen_w >= 1000:
            # На ПК запускаем комфортное горизонтальное окно (16:9)
            HEIGHT = int(screen_h * 0.78)
            WIDTH = int(HEIGHT * (16 / 9))
        else:
            WIDTH, HEIGHT = screen_w, screen_h
    else:
        # Телефон в вертикальном режиме
        WIDTH, HEIGHT = screen_w, screen_h
else:
    WIDTH, HEIGHT = BASE_LANDSCAPE

IS_LANDSCAPE = WIDTH > HEIGHT
SCALE_X = 1.0
SCALE_Y = 1.0
S = 1.0

font_big = None
font_med = None
font_small = None
font_tiny = None
PAN_X = 0
PAN_Y = 0


def sx(val):
    return int(val * SCALE_X)


def sy(val):
    return int(val * SCALE_Y)


def ss(val):
    return max(1, int(val * S))


def update_dimensions(new_w, new_h):
    global WIDTH, HEIGHT, IS_LANDSCAPE, SCALE_X, SCALE_Y, S, PAN_X, PAN_Y
    global font_big, font_med, font_small, font_tiny

    WIDTH = max(320, new_w)
    HEIGHT = max(320, new_h)
    IS_LANDSCAPE = WIDTH > HEIGHT

    base_w, base_h = BASE_LANDSCAPE if IS_LANDSCAPE else BASE_PORTRAIT
    SCALE_X = WIDTH / float(base_w)
    SCALE_Y = HEIGHT / float(base_h)
    S = min(SCALE_X, SCALE_Y)

    if IS_LANDSCAPE:
        # В горизонтальном режиме кухня в левой части экрана
        PAN_X = int(WIDTH * 0.28)
        PAN_Y = int(HEIGHT * 0.50)
    else:
        # В вертикальном режиме кухня по центру, сдвинута вниз от безопасной зоны
        PAN_X = int(WIDTH * 0.50)
        PAN_Y = int(HEIGHT * 0.43)

    font_big = pygame.font.SysFont("arial", ss(20), bold=True)
    font_med = pygame.font.SysFont("arial", ss(15), bold=True)
    font_small = pygame.font.SysFont("arial", ss(13))
    font_tiny = pygame.font.SysFont("arial", ss(11), bold=True)


update_dimensions(WIDTH, HEIGHT)

# Цвета кухни
BG_WALL = (245, 235, 220)
TABLE_COLOR = (160, 110, 70)
STOVE_COLOR = (70, 75, 80)
BURNER_OFF = (40, 40, 45)
BURNER_ON = (230, 80, 30)
PAN_COLOR = (45, 45, 50)
EGG_WHITE = (252, 250, 245)
EGG_YOLK = (255, 195, 20)

# Цвета интерфейса и дерева технологий
UI_BG = (28, 32, 42)
PANEL_DARK = (22, 25, 34)
CARD_BG = (38, 44, 58)
TAB_ACTIVE = (70, 150, 95)
TAB_INACTIVE = (52, 58, 72)

NODE_MAXED = (65, 145, 95)
NODE_UNLOCKED = (60, 120, 185)
NODE_AVAILABLE = (195, 145, 45)
NODE_LOCKED = (55, 60, 72)
LINE_ACTIVE = (110, 195, 130)
LINE_LOCKED = (65, 72, 88)

BTN_COLOR = (70, 155, 90)
BTN_DISABLED = (80, 85, 95)
TEXT_COLOR = (255, 255, 255)
TEXT_MUTED = (190, 198, 212)
GOLD_COLOR = (255, 215, 0)
GOAL_BAR_BG = (35, 40, 52)
GOAL_BAR_FILL = (255, 195, 20)
