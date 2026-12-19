import pygame
import random
import math

# Инициализация Pygame
pygame.init()

# Адаптация под экран телефона (портретный режим)
info = pygame.display.Info()
if info.current_w > 0 and info.current_h > 0 and info.current_w < info.current_h:
    WIDTH, HEIGHT = info.current_w, info.current_h
else:
    # Базовое разрешение 9:16 для теста на ПК или если ориентация не определилась
    WIDTH, HEIGHT = 450, 800

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Симулятор Шефа: Яичница")
clock = pygame.time.Clock()

# Коэффициент масштабирования под разные экраны смартфонов
SCALE_X = WIDTH / 450.0
SCALE_Y = HEIGHT / 800.0
S = min(SCALE_X, SCALE_Y)


def sx(val):
    return int(val * SCALE_X)


def sy(val):
    return int(val * SCALE_Y)


def ss(val):
    return max(1, int(val * S))


# Цвета
BG_WALL = (245, 235, 220)
TABLE_COLOR = (160, 110, 70)
STOVE_COLOR = (70, 75, 80)
BURNER_OFF = (40, 40, 45)
BURNER_ON = (230, 80, 30)
PAN_COLOR = (45, 45, 50)
EGG_WHITE = (252, 250, 245)
EGG_YOLK = (255, 195, 20)
UI_BG = (50, 45, 45)
BTN_COLOR = (80, 160, 90)
BTN_DISABLED = (100, 100, 100)
TEXT_COLOR = (255, 255, 255)
GOLD_COLOR = (255, 215, 0)

# Адаптивные шрифты
font_big = pygame.font.SysFont("arial", ss(24), bold=True)
font_med = pygame.font.SysFont("arial", ss(17), bold=True)
font_small = pygame.font.SysFont("arial", ss(14))

# Состояние игры
coins = 0
cook_progress = 0.0
is_cooking = False

# Координаты центра сковороды
PAN_X = sx(225)
PAN_Y = sy(245)

# Характеристики и улучшения
upgrades = {
    "eggs": {
        "name": "Больше яиц",
        "desc": "+1 яйцо на сковороду (базовый доход)",
        "level": 1,
        "cost": 15,
        "cost_mult": 1.6,
        "base_bonus": 5
    },
    "spices": {
        "name": "Специи и соль",
        "desc": "+25% к итоговой цене блюда",
        "level": 0,
        "cost": 25,
        "cost_mult": 1.8
    },
    "veggies": {
        "name": "Овощи и зелень",
        "desc": "+15 монет за каждую добавку",
        "level": 0,
        "cost": 50,
        "cost_mult": 1.7
    },
    "stove": {
        "name": "Мощная конфорка",
        "desc": "Ускоряет жарку на 20%",
        "level": 1,
        "cost": 30,
        "cost_mult": 1.9
    },
    "auto_chef": {
        "name": "Авто-повар",
        "desc": "Сам жарит яичницу (скорость растет)",
        "level": 0,
        "cost": 100,
        "cost_mult": 2.2
    }
}

floating_texts = []
toppings_coords = []


def generate_toppings():
    """Генерирует случайные координаты для специй и овощей на сковороде"""
    global toppings_coords
    toppings_coords = []
    for _ in range(upgrades["spices"]["level"] * 8):
        angle = random.uniform(0, 2 * math.pi)
        dist = random.uniform(ss(8), ss(55))
        toppings_coords.append(("spice", PAN_X + math.cos(angle) * dist, PAN_Y + math.sin(angle) * dist))
    for _ in range(upgrades["veggies"]["level"] * 3):
        angle = random.uniform(0, 2 * math.pi)
        dist = random.uniform(ss(12), ss(50))
        color = (220, 50, 40) if random.random() > 0.5 else (60, 180, 75)
        toppings_coords.append(("veggie", PAN_X + math.cos(angle) * dist, PAN_Y + math.sin(angle) * dist, color))


def calculate_reward():
    """Считает итоговую награду за одну порцию"""
    base = upgrades["eggs"]["level"] * upgrades["eggs"]["base_bonus"]
    veggie_bonus = upgrades["veggies"]["level"] * 15
    spice_mult = 1.0 + (upgrades["spices"]["level"] * 0.25)
    return int((base + veggie_bonus) * spice_mult)


def draw_chef(surface, x, y, cooking):
    """Рисует парня-повара за столом"""
    pygame.draw.rect(surface, (240, 240, 245), (x - ss(35), y + ss(28), ss(70), ss(85)), border_radius=ss(12))
    pygame.draw.circle(surface, (255, 210, 175), (x, y), ss(26))
    pygame.draw.circle(surface, (30, 30, 30), (x - ss(9), y - ss(4)), ss(3))
    pygame.draw.circle(surface, (30, 30, 30), (x + ss(9), y - ss(4)), ss(3))
    pygame.draw.arc(surface, (30, 30, 30), (x - ss(9), y, ss(18), ss(11)), math.pi, 2 * math.pi, max(1, ss(2)))
    pygame.draw.rect(surface, (255, 255, 255), (x - ss(22), y - ss(42), ss(44), ss(22)), border_radius=ss(4))
    pygame.draw.circle(surface, (255, 255, 255), (x - ss(15), y - ss(46)), ss(14))
    pygame.draw.circle(surface, (255, 255, 255), (x, y - ss(50)), ss(17))
    pygame.draw.circle(surface, (255, 255, 255), (x + ss(15), y - ss(46)), ss(14))
    hand_y = y + ss(45) + (math.sin(pygame.time.get_ticks() * 0.02) * ss(8) if cooking else 0)
    pygame.draw.circle(surface, (255, 210, 175), (x + ss(42), int(hand_y)), ss(11))


def draw_kitchen(surface):
    """Отрисовка верхней зоны: кухня, плита и яичница"""
    kitchen_h = sy(370)
    pygame.draw.rect(surface, BG_WALL, (0, 0, WIDTH, kitchen_h))
    draw_chef(surface, sx(225), sy(100), is_cooking or upgrades["auto_chef"]["level"] > 0)

    # Кухонный стол
    pygame.draw.rect(surface, TABLE_COLOR, (0, sy(175), WIDTH, sy(195)))
    pygame.draw.line(surface, (120, 80, 45), (0, sy(175)), (WIDTH, sy(175)), max(2, sy(5)))

    # Плита
    pygame.draw.rect(surface, STOVE_COLOR, (sx(95), sy(165), sx(260), sy(165)), border_radius=ss(12))
    for i in range(4):
        pygame.draw.circle(surface, (30, 30, 35), (sx(145 + i * 53), sy(315)), ss(8))

    # Конфорка
    burner_col = BURNER_ON if (is_cooking or upgrades["auto_chef"]["level"] > 0) else BURNER_OFF
    pygame.draw.circle(surface, burner_col, (PAN_X, PAN_Y), ss(78))

    # Сковорода и ручка
    pygame.draw.rect(surface, (30, 30, 35), (PAN_X + ss(65), PAN_Y - ss(8), ss(95), ss(16)), border_radius=ss(6))
    pygame.draw.circle(surface, PAN_COLOR, (PAN_X, PAN_Y), ss(70))
    pygame.draw.circle(surface, (60, 60, 65), (PAN_X, PAN_Y), ss(64))

    # Яичница
    if cook_progress > 0:
        scale = min(1.0, 0.4 + (cook_progress / 100.0) * 0.6)
        white_radius = int(ss(55) * scale)
        pygame.draw.circle(surface, EGG_WHITE, (PAN_X, PAN_Y), white_radius)

        num_yolks = min(5, upgrades["eggs"]["level"])
        if num_yolks == 1:
            pygame.draw.circle(surface, EGG_YOLK, (PAN_X, PAN_Y), int(ss(17) * scale))
        else:
            for i in range(num_yolks):
                ang = (2 * math.pi / num_yolks) * i
                yx = PAN_X + math.cos(ang) * (ss(24) * scale)
                yy = PAN_Y + math.sin(ang) * (ss(24) * scale)
                pygame.draw.circle(surface, EGG_YOLK, (int(yx), int(yy)), int(ss(12) * scale))

        if cook_progress > 30:
            for item in toppings_coords:
                if item[0] == "spice":
                    pygame.draw.circle(surface, (40, 30, 25), (int(item[1]), int(item[2])), max(1, ss(2)))
                elif item[0] == "veggie":
                    pygame.draw.circle(surface, item[3], (int(item[1]), int(item[2])), max(2, ss(4)))

    # Полоска прогресса готовки
    bar_w = sx(180)
    bar_h = sy(16)
    bar_x = PAN_X - bar_w // 2
    bar_y = sy(138)
    pygame.draw.rect(surface, (40, 40, 40), (bar_x, bar_y, bar_w, bar_h), border_radius=ss(8))
    fill_w = int((bar_w - 4) * (cook_progress / 100.0))
    if fill_w > 0:
        pygame.draw.rect(surface, (100, 220, 100), (bar_x + 2, bar_y + 2, fill_w, bar_h - 4), border_radius=ss(6))

    hint = font_small.render("Тапай по сковороде, чтобы жарить!", True, (60, 50, 40))
    surface.blit(hint, (WIDTH // 2 - hint.get_width() // 2, sy(342)))


def draw_ui(surface):
    """Отрисовка нижней зоны: баланс и магазин улучшений"""
    ui_top = sy(370)
    pygame.draw.rect(surface, UI_BG, (0, ui_top, WIDTH, HEIGHT - ui_top))
    pygame.draw.line(surface, (90, 85, 85), (0, ui_top), (WIDTH, ui_top), 3)

    coins_txt = font_big.render(f"Монеты: {coins}", True, GOLD_COLOR)
    reward_txt = font_small.render(f"+{calculate_reward()} / порция", True, (200, 230, 200))
    surface.blit(coins_txt, (sx(16), ui_top + sy(10)))
    surface.blit(reward_txt, (WIDTH - reward_txt.get_width() - sx(16), ui_top + sy(16)))

    y_offset = ui_top + sy(48)
    btn_h = sy(68)
    btn_gap = sy(8)
    btn_rects = {}

    for key, upg in upgrades.items():
        rect = pygame.Rect(sx(14), y_offset, WIDTH - sx(28), btn_h)
        btn_rects[key] = rect

        can_afford = coins >= upg["cost"]
        color = BTN_COLOR if can_afford else BTN_DISABLED

        pygame.draw.rect(surface, color, rect, border_radius=ss(10))
        pygame.draw.rect(surface, (255, 255, 255), rect, 1, border_radius=ss(10))

        title = font_med.render(f"{upg['name']} [Ур. {upg['level']}]", True, TEXT_COLOR)
        desc = font_small.render(upg["desc"], True, (230, 230, 230))
        cost = font_med.render(f"{upg['cost']} монет", True, GOLD_COLOR if can_afford else (190, 190, 190))

        surface.blit(title, (rect.x + sx(12), rect.y + sy(8)))
        surface.blit(desc, (rect.x + sx(12), rect.y + sy(36)))
        surface.blit(cost, (rect.right - cost.get_width() - sx(12), rect.y + sy(8)))

        y_offset += btn_h + btn_gap

    return btn_rects


def handle_tap(mx, my, btn_rects):
    """Обработка нажатия/тапа по координатам"""
    global cook_progress, is_cooking, coins
    pan_touch_rect = pygame.Rect(PAN_X - ss(95), PAN_Y - ss(95), ss(190), ss(190))

    if pan_touch_rect.collidepoint(mx, my):
        if cook_progress == 0:
            generate_toppings()
        cook_progress += 18 * (1 + (upgrades["stove"]["level"] - 1) * 0.2)
        is_cooking = True

    for key, rect in btn_rects.items():
        if rect.collidepoint(mx, my):
            upg = upgrades[key]
            if coins >= upg["cost"]:
                coins -= upg["cost"]
                upg["level"] += 1
                upg["cost"] = int(upg["cost"] * upg["cost_mult"])
                generate_toppings()


# Основной игровой цикл
running = True
btn_rects = {}

while running:
    dt = clock.tick(60) / 1000.0
    is_cooking = False

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            handle_tap(event.pos[0], event.pos[1], btn_rects)

        if event.type == pygame.FINGERDOWN:
            tx = int(event.x * WIDTH)
            ty = int(event.y * HEIGHT)
            handle_tap(tx, ty, btn_rects)

    if upgrades["auto_chef"]["level"] > 0:
        if cook_progress == 0:
            generate_toppings()
        auto_speed = upgrades["auto_chef"]["level"] * 12 * (1 + (upgrades["stove"]["level"] - 1) * 0.2)
        cook_progress += auto_speed * dt

    if cook_progress >= 100.0:
        reward = calculate_reward()
        coins += reward
        cook_progress = 0.0
        floating_texts.append([f"+{reward}", PAN_X - sx(20), PAN_Y - sy(30), 1.0])

    draw_kitchen(screen)
    btn_rects = draw_ui(screen)

    for ft in floating_texts[:]:
        txt_surf = font_big.render(ft[0], True, GOLD_COLOR)
        screen.blit(txt_surf, (int(ft[1]), int(ft[2])))
        ft[2] -= sy(40) * dt
        ft[3] -= dt
        if ft[3] <= 0:
            floating_texts.remove(ft)

    pygame.display.flip()

pygame.quit()
