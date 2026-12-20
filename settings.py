import pygame

pygame.init()

# Базовое портретное разрешение (9:16)
BASE_W, BASE_H = 450, 800

info = pygame.display.Info()
screen_w, screen_h = info.current_w, info.current_h

if screen_w > 0 and screen_h > 0:
    if screen_w < screen_h:
        # Портретный экран (телефон)
        WIDTH, HEIGHT = screen_w, screen_h
    else:
        # Горизонтальный экран (ПК): берем 85% высоты монитора и считаем ширину 9:16
        HEIGHT = int(screen_h * 0.85)
        WIDTH = int(HEIGHT * (BASE_W / BASE_H))
else:
    WIDTH, HEIGHT = BASE_W, BASE_H

SCALE_X = WIDTH / float(BASE_W)
SCALE_Y = HEIGHT / float(BASE_H)
S = min(SCALE_X, SCALE_Y)

font_big = None
font_med = None
font_small = None
PAN_X = 0
PAN_Y = 0


def sx(val):
    return int(val * SCALE_X)


def sy(val):
    return int(val * SCALE_Y)


def ss(val):
    return max(1, int(val * S))


def update_dimensions(new_w, new_h):
    """Пересчитывает масштабы и шрифты при изменении размера окна"""
    global WIDTH, HEIGHT, SCALE_X, SCALE_Y, S, PAN_X, PAN_Y
    global font_big, font_med, font_small

    WIDTH = max(270, new_w)
    HEIGHT = max(480, new_h)
    SCALE_X = WIDTH / float(BASE_W)
    SCALE_Y = HEIGHT / float(BASE_H)
    S = min(SCALE_X, SCALE_Y)

    PAN_X = sx(225)
    PAN_Y = sy(245)

    font_big = pygame.font.SysFont("arial", ss(22), bold=True)
    font_med = pygame.font.SysFont("arial", ss(16), bold=True)
    font_small = pygame.font.SysFont("arial", ss(13))


# Инициализируем стартовые размеры
update_dimensions(WIDTH, HEIGHT)

# Цветовая палитра
BG_WALL = (245, 235, 220)
TABLE_COLOR = (160, 110, 70)
STOVE_COLOR = (70, 75, 80)
BURNER_OFF = (40, 40, 45)
BURNER_ON = (230, 80, 30)
PAN_COLOR = (45, 45, 50)
EGG_WHITE = (252, 250, 245)
EGG_YOLK = (255, 195, 20)

UI_BG = (45, 42, 46)
PANEL_DARK = (32, 30, 34)
TAB_ACTIVE = (80, 160, 90)
TAB_INACTIVE = (65, 62, 68)
BTN_COLOR = (75, 155, 85)
BTN_DISABLED = (90, 90, 95)
TEXT_COLOR = (255, 255, 255)
TEXT_MUTED = (200, 200, 205)
GOLD_COLOR = (255, 215, 0)
GOAL_BAR_BG = (30, 30, 35)
GOAL_BAR_FILL = (255, 195, 20)
