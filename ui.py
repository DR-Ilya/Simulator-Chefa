import math
import pygame
import settings
from settings import (
    sx, sy, ss,
    BG_WALL, TABLE_COLOR, STOVE_COLOR, BURNER_OFF, BURNER_ON,
    PAN_COLOR, EGG_WHITE, EGG_YOLK, UI_BG, PANEL_DARK,
    TAB_ACTIVE, TAB_INACTIVE, BTN_COLOR, BTN_DISABLED,
    TEXT_COLOR, TEXT_MUTED, GOLD_COLOR, GOAL_BAR_BG, GOAL_BAR_FILL
)


def draw_top_hud(surface, state):
    """Верхняя панель: баланс, доход и текущая цель"""
    hud_h = sy(95)
    pygame.draw.rect(surface, PANEL_DARK, (0, 0, settings.WIDTH, hud_h))
    pygame.draw.line(surface, (80, 80, 85), (0, hud_h), (settings.WIDTH, hud_h), 2)

    # Монеты и доход за порцию
    coins_txt = settings.font_big.render(f"Монеты: {state.coins}", True, GOLD_COLOR)
    reward_txt = settings.font_med.render(f"+{state.calculate_reward()} / порция", True, (130, 230, 140))
    surface.blit(coins_txt, (sx(14), sy(10)))
    surface.blit(reward_txt, (settings.WIDTH - reward_txt.get_width() - sx(14), sy(14)))

    # Блок текущей цели
    goal, current, target = state.get_goal_progress()
    bar_x = sx(14)
    bar_y = sy(64)
    bar_w = settings.WIDTH - sx(28)
    bar_h = sy(18)

    if goal:
        g_text = settings.font_small.render(
            f"Цель: {goal['desc']} ({min(current, target)}/{target})  [+{goal['reward']} м.]",
            True, TEXT_COLOR
        )
        surface.blit(g_text, (bar_x, sy(42)))

        pygame.draw.rect(surface, GOAL_BAR_BG, (bar_x, bar_y, bar_w, bar_h), border_radius=ss(6))
        ratio = min(1.0, current / float(target))
        if ratio > 0:
            pygame.draw.rect(surface, GOAL_BAR_FILL, (bar_x + 2, bar_y + 2, int((bar_w - 4) * ratio), bar_h - 4), border_radius=ss(5))
    else:
        done_txt = settings.font_med.render("Все цели выполнены! Вы — легенда кухни!", True, GOLD_COLOR)
        surface.blit(done_txt, (bar_x, sy(48)))


def draw_chef(surface, x, y, cooking):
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


def draw_kitchen_tab(surface, state):
    """Вкладка Кухни (основной экран готовки)"""
    top_y = sy(95)
    bottom_y = settings.HEIGHT - sy(65)
    pygame.draw.rect(surface, BG_WALL, (0, top_y, settings.WIDTH, bottom_y - top_y))

    active_heat = state.is_cooking or state.get_auto_speed() > 0
    draw_chef(surface, sx(225), sy(160), active_heat)

    # Стол
    pygame.draw.rect(surface, TABLE_COLOR, (0, sy(235), settings.WIDTH, bottom_y - sy(235)))
    pygame.draw.line(surface, (120, 80, 45), (0, sy(235)), (settings.WIDTH, sy(235)), max(2, sy(5)))

    # Плита
    stove_y = sy(225)
    pygame.draw.rect(surface, STOVE_COLOR, (sx(85), stove_y, sx(280), sy(230)), border_radius=ss(14))
    for i in range(4):
        pygame.draw.circle(surface, (30, 30, 35), (sx(140 + i * 56), sy(430)), ss(10))

    # Сковорода и конфорка
    pan_cx, pan_cy = settings.PAN_X, sy(325)
    burner_col = BURNER_ON if active_heat else BURNER_OFF
    pygame.draw.circle(surface, burner_col, (pan_cx, pan_cy), ss(92))

    pygame.draw.rect(surface, (30, 30, 35), (pan_cx + ss(75), pan_cy - ss(9), ss(105), ss(18)), border_radius=ss(6))
    pygame.draw.circle(surface, PAN_COLOR, (pan_cx, pan_cy), ss(82))
    pygame.draw.circle(surface, (60, 60, 65), (pan_cx, pan_cy), ss(75))

    # Яичница
    if state.cook_progress > 0:
        scale = min(1.0, 0.4 + (state.cook_progress / 100.0) * 0.6)
        white_r = int(ss(65) * scale)
        pygame.draw.circle(surface, EGG_WHITE, (pan_cx, pan_cy), white_r)

        eggs_lvl = state.get_upgrade("eggs")["level"]
        num_yolks = min(6, eggs_lvl)
        if num_yolks == 1:
            pygame.draw.circle(surface, EGG_YOLK, (pan_cx, pan_cy), int(ss(20) * scale))
        else:
            for i in range(num_yolks):
                ang = (2 * math.pi / num_yolks) * i
                yx = pan_cx + math.cos(ang) * (ss(28) * scale)
                yy = pan_cy + math.sin(ang) * (ss(28) * scale)
                pygame.draw.circle(surface, EGG_YOLK, (int(yx), int(yy)), int(ss(13) * scale))

        if state.cook_progress > 25:
            offset_y = pan_cy - settings.PAN_Y
            for item in state.toppings_coords:
                tx, ty = int(item[1]), int(item[2] + offset_y)
                if item[0] == "spice":
                    pygame.draw.circle(surface, (40, 30, 25), (tx, ty), max(1, ss(2)))
                elif item[0] == "veggie":
                    pygame.draw.circle(surface, item[3], (tx, ty), max(2, ss(4)))
                elif item[0] == "bacon":
                    pygame.draw.rect(surface, (190, 65, 65), (tx - ss(6), ty - ss(3), ss(12), ss(6)), border_radius=2)

    # Полоса прогресса готовки
    bar_w = sx(220)
    bar_h = sy(20)
    bar_x = pan_cx - bar_w // 2
    bar_y = sy(195)
    pygame.draw.rect(surface, (40, 40, 40), (bar_x, bar_y, bar_w, bar_h), border_radius=ss(8))
    fill_w = int((bar_w - 4) * (state.cook_progress / 100.0))
    if fill_w > 0:
        pygame.draw.rect(surface, (100, 220, 100), (bar_x + 2, bar_y + 2, fill_w, bar_h - 4), border_radius=ss(6))

    # Статистика и подсказка
    stats = settings.font_small.render(f"Приготовлено порций: {state.total_cooked}", True, (245, 235, 220))
    hint = settings.font_med.render("Тапай по сковороде, чтобы жарить!", True, (255, 245, 230))
    surface.blit(stats, (settings.WIDTH // 2 - stats.get_width() // 2, sy(475)))
    surface.blit(hint, (settings.WIDTH // 2 - hint.get_width() // 2, sy(505)))

    # Всплывающий текст монет
    for ft in state.floating_texts:
        txt_surf = settings.font_big.render(ft[0], True, GOLD_COLOR)
        surface.blit(txt_surf, (int(ft[1]), int(ft[2] + (pan_cy - settings.PAN_Y))))

    return pygame.Rect(pan_cx - ss(110), pan_cy - ss(110), ss(220), ss(220))


def draw_shop_tab(surface, state):
    """Вкладка Прокачки со скроллом для большого числа улучшений"""
    top_y = sy(95)
    bottom_y = settings.HEIGHT - sy(65)
    area_h = bottom_y - top_y
    pygame.draw.rect(surface, UI_BG, (0, top_y, settings.WIDTH, area_h))

    card_h = sy(74)
    gap = sy(10)
    total_content_h = len(state.upgrades) * (card_h + gap) + sy(20)
    max_scroll = max(0, total_content_h - area_h)
    state.shop_scroll_y = max(-max_scroll, min(0, state.shop_scroll_y))

    # Обрезаем отрисовку строго внутри области списка
    clip_rect = pygame.Rect(0, top_y, settings.WIDTH, area_h)
    surface.set_clip(clip_rect)

    btn_rects = {}
    y_cursor = top_y + sy(12) + state.shop_scroll_y

    for upg in state.upgrades:
        rect = pygame.Rect(sx(14), y_cursor, settings.WIDTH - sx(28), card_h)
        if rect.bottom >= top_y and rect.top <= bottom_y:
            btn_rects[upg["id"]] = rect
            can_afford = state.coins >= upg["cost"]
            bg_col = BTN_COLOR if can_afford else BTN_DISABLED

            pygame.draw.rect(surface, bg_col, rect, border_radius=ss(10))
            pygame.draw.rect(surface, (255, 255, 255), rect, 1, border_radius=ss(10))

            title = settings.font_med.render(f"{upg['name']} [Ур. {upg['level']}]", True, TEXT_COLOR)
            desc = settings.font_small.render(upg["desc"], True, TEXT_MUTED)
            cost = settings.font_med.render(f"{upg['cost']} м.", True, GOLD_COLOR if can_afford else (195, 195, 195))

            surface.blit(title, (rect.x + sx(12), rect.y + sy(10)))
            surface.blit(desc, (rect.x + sx(12), rect.y + sy(40)))
            surface.blit(cost, (rect.right - cost.get_width() - sx(12), rect.y + sy(10)))

        y_cursor += card_h + gap

    surface.set_clip(None)
    return btn_rects


def draw_bottom_tabs(surface, state):
    """Нижняя панель переключения вкладок"""
    tab_h = sy(65)
    tab_y = settings.HEIGHT - tab_h
    half_w = settings.WIDTH // 2

    kitchen_rect = pygame.Rect(0, tab_y, half_w, tab_h)
    shop_rect = pygame.Rect(half_w, tab_y, settings.WIDTH - half_w, tab_h)

    k_col = TAB_ACTIVE if state.active_tab == "kitchen" else TAB_INACTIVE
    s_col = TAB_ACTIVE if state.active_tab == "shop" else TAB_INACTIVE

    pygame.draw.rect(surface, k_col, kitchen_rect)
    pygame.draw.rect(surface, s_col, shop_rect)
    pygame.draw.line(surface, (30, 30, 35), (0, tab_y), (settings.WIDTH, tab_y), 2)
    pygame.draw.line(surface, (30, 30, 35), (half_w, tab_y), (half_w, settings.HEIGHT), 2)

    k_txt = settings.font_big.render("Кухня", True, TEXT_COLOR)
    s_txt = settings.font_big.render("Прокачка", True, TEXT_COLOR)

    surface.blit(k_txt, (kitchen_rect.centerx - k_txt.get_width() // 2, kitchen_rect.centery - k_txt.get_height() // 2))
    surface.blit(s_txt, (shop_rect.centerx - s_txt.get_width() // 2, shop_rect.centery - s_txt.get_height() // 2))

    # Индикатор доступной покупки на вкладке магазина
    if any(state.coins >= u["cost"] for u in state.upgrades) and state.active_tab != "shop":
        pygame.draw.circle(surface, GOLD_COLOR, (shop_rect.right - sx(24), shop_rect.top + sy(18)), ss(7))

    return kitchen_rect, shop_rect
