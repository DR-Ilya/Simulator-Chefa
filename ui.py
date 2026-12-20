import math
import pygame
import settings
from data import ENDINGS
from settings import (
    ss,
    BG_WALL, TABLE_COLOR, STOVE_COLOR, BURNER_OFF, BURNER_ON,
    PAN_COLOR, EGG_WHITE, EGG_YOLK, UI_BG, PANEL_DARK, CARD_BG,
    TAB_ACTIVE, TAB_INACTIVE,
    NODE_MAXED, NODE_UNLOCKED, NODE_AVAILABLE, NODE_LOCKED,
    LINE_ACTIVE, LINE_LOCKED,
    BTN_COLOR, BTN_DISABLED, TEXT_COLOR, TEXT_MUTED,
    GOLD_COLOR, GOAL_BAR_BG, GOAL_BAR_FILL
)

_tree_font_cache = {}


def get_scaled_tree_font(size):
    size = max(8, int(size))
    if size not in _tree_font_cache:
        _tree_font_cache[size] = pygame.font.SysFont("arial", size, bold=True)
    return _tree_font_cache[size]


def draw_star_icon(surface, cx, cy, outer_r, color):
    """Рисует аккуратную пятиконечную звезду средствами Pygame"""
    points = []
    inner_r = outer_r * 0.44
    for i in range(10):
        angle = -math.pi / 2 + i * (math.pi / 5)
        r = outer_r if i % 2 == 0 else inner_r
        points.append((cx + math.cos(angle) * r, cy + math.sin(angle) * r))
    pygame.draw.polygon(surface, color, points)


def get_layout():
    w, h = settings.WIDTH, settings.HEIGHT
    top_safe = ss(36) if not settings.IS_LANDSCAPE else ss(24)

    if settings.IS_LANDSCAPE:
        hud_h = ss(66)
        bottom_y = h - hud_h
        split_x = int(w * 0.54)
        return {
            "top_safe": top_safe,
            "bottom_y": bottom_y,
            "hud_rect": pygame.Rect(0, bottom_y, w, hud_h),
            "kitchen_rect": pygame.Rect(0, top_safe, split_x, bottom_y - top_safe),
            "tree_area_rect": pygame.Rect(split_x, top_safe, w - split_x, bottom_y - top_safe),
        }
    else:
        tab_h = ss(52)
        hud_h = ss(84)
        bottom_y = h - tab_h - hud_h
        return {
            "top_safe": top_safe,
            "bottom_y": bottom_y,
            "hud_rect": pygame.Rect(0, bottom_y, w, hud_h),
            "tab_rect": pygame.Rect(0, h - tab_h, w, tab_h),
            "kitchen_rect": pygame.Rect(0, top_safe, w, bottom_y - top_safe),
            "tree_area_rect": pygame.Rect(0, top_safe, w, bottom_y - top_safe),
        }


def draw_safe_top_bar(surface, top_safe):
    if top_safe > 0:
        pygame.draw.rect(surface, PANEL_DARK, (0, 0, settings.WIDTH, top_safe))


def draw_chef(surface, x, y, cooking, stir_anim, energy):
    pygame.draw.rect(surface, (240, 240, 245), (x - ss(30), y + ss(24), ss(60), ss(72)), border_radius=ss(10))
    pygame.draw.circle(surface, (255, 210, 175), (x, y), ss(22))
    pygame.draw.circle(surface, (30, 30, 30), (x - ss(8), y - ss(3)), ss(2))
    pygame.draw.circle(surface, (30, 30, 30), (x + ss(8), y - ss(3)), ss(2))

    # Выражение лица зависит от бодрости повара
    if energy >= 30:
        pygame.draw.arc(surface, (30, 30, 30), (x - ss(8), y, ss(16), ss(9)), math.pi, 2 * math.pi, max(1, ss(2)))
    else:
        pygame.draw.arc(surface, (30, 30, 30), (x - ss(8), y + ss(4), ss(16), ss(8)), 0, math.pi, max(1, ss(2)))

    pygame.draw.rect(surface, (255, 255, 255), (x - ss(19), y - ss(36), ss(38), ss(19)), border_radius=ss(4))
    pygame.draw.circle(surface, (255, 255, 255), (x - ss(13), y - ss(39)), ss(12))
    pygame.draw.circle(surface, (255, 255, 255), (x, y - ss(43)), ss(15))
    pygame.draw.circle(surface, (255, 255, 255), (x + ss(13), y - ss(39)), ss(12))

    wave = math.sin(pygame.time.get_ticks() * 0.015) * ss(4) if cooking else 0
    stir_offset = -ss(10) if stir_anim > 0 else 0
    hand_y = y + ss(38) + wave + stir_offset
    pygame.draw.circle(surface, (255, 210, 175), (x + ss(36), int(hand_y)), ss(9))


def draw_kitchen_area(surface, state, area_rect):
    surface.set_clip(area_rect)
    pygame.draw.rect(surface, BG_WALL, area_rect)

    pan_x, pan_y = settings.PAN_X, settings.PAN_Y

    chef_y = pan_y - ss(145)
    draw_chef(surface, pan_x, chef_y, state.is_cooking, state.stir_anim, state.chef_energy)

    table_y = pan_y - ss(82)
    pygame.draw.rect(surface, TABLE_COLOR, (area_rect.x, table_y, area_rect.w, area_rect.bottom - table_y))
    pygame.draw.line(surface, (120, 80, 45), (area_rect.x, table_y), (area_rect.right, table_y), max(2, ss(4)))

    stove_w = ss(250)
    stove_h = ss(205)
    stove_x = pan_x - stove_w // 2
    stove_y = pan_y - ss(90)
    pygame.draw.rect(surface, STOVE_COLOR, (stove_x, stove_y, stove_w, stove_h), border_radius=ss(14))
    for i in range(4):
        kx = stove_x + ss(45) + i * ss(53)
        ky = stove_y + stove_h - ss(18)
        pygame.draw.circle(surface, (30, 30, 35), (kx, ky), ss(8))

    shake_x = int(math.sin(state.stir_anim * 60) * ss(5)) if state.stir_anim > 0 else 0
    pan_cx, pan_cy = pan_x + shake_x, pan_y
    burner_col = BURNER_ON if state.is_cooking else BURNER_OFF
    pygame.draw.circle(surface, burner_col, (pan_x, pan_cy), ss(84))

    pygame.draw.rect(surface, (30, 30, 35), (pan_cx + ss(68), pan_cy - ss(8), ss(92), ss(16)), border_radius=ss(6))
    pygame.draw.circle(surface, PAN_COLOR, (pan_cx, pan_cy), ss(74))
    pygame.draw.circle(surface, (60, 60, 65), (pan_cx, pan_cy), ss(68))

    duration = state.get_cook_duration()
    progress = min(1.0, state.cook_elapsed / duration) if state.is_cooking else 0.0
    p_start, p_end = state.get_perfect_window()
    in_perfect = state.is_cooking and (p_start <= progress <= p_end)

    if state.is_cooking:
        scale = 0.45 + progress * 0.55
        white_r = int(ss(58) * scale)
        pygame.draw.circle(surface, EGG_WHITE, (pan_cx, pan_cy), white_r)

        eggs_lvl = state.get_node("more_eggs")["level"] + 1
        num_yolks = min(6, eggs_lvl)
        if num_yolks == 1:
            pygame.draw.circle(surface, EGG_YOLK, (pan_cx, pan_cy), int(ss(18) * scale))
        else:
            for i in range(num_yolks):
                ang = (2 * math.pi / num_yolks) * i
                yx = pan_cx + math.cos(ang) * (ss(25) * scale)
                yy = pan_cy + math.sin(ang) * (ss(25) * scale)
                pygame.draw.circle(surface, EGG_YOLK, (int(yx), int(yy)), int(ss(12) * scale))

        if progress > 0.25:
            for item in state.toppings_coords:
                tx, ty = int(item[1] + shake_x), int(item[2])
                if item[0] == "spice":
                    pygame.draw.circle(surface, (40, 30, 25), (tx, ty), max(1, ss(2)))
                elif item[0] == "veggie":
                    pygame.draw.circle(surface, item[3], (tx, ty), max(2, ss(4)))
                elif item[0] == "bacon":
                    pygame.draw.rect(surface, (190, 65, 65), (tx - ss(5), ty - ss(3), ss(10), ss(6)), border_radius=2)
                elif item[0] == "cheese":
                    pygame.draw.circle(surface, (255, 225, 110), (tx, ty), max(2, ss(3)))

    # Шкала готовки с золотой зоной идеальной прожарки
    bar_w = ss(230)
    bar_h = ss(24)
    bar_x = pan_x - bar_w // 2
    bar_y = stove_y - ss(30)
    pygame.draw.rect(surface, (35, 38, 46), (bar_x, bar_y, bar_w, bar_h), border_radius=ss(7))

    # Подсветка золотой зоны на шкале
    inner_w = bar_w - 4
    pz_x = bar_x + 2 + int(inner_w * p_start)
    pz_w = max(4, int(inner_w * (p_end - p_start)))
    pygame.draw.rect(surface, (140, 115, 30), (pz_x, bar_y + 2, pz_w, bar_h - 4))

    if state.is_cooking:
        fill_w = int(inner_w * progress)
        if fill_w > 0:
            fill_col = GOLD_COLOR if in_perfect else (95, 215, 115)
            pygame.draw.rect(surface, fill_col, (bar_x + 2, bar_y + 2, fill_w, bar_h - 4), border_radius=ss(5))
        pygame.draw.rect(surface, GOLD_COLOR, (pz_x, bar_y + 2, pz_w, bar_h - 4), 2)

        rem = max(0.0, duration - state.cook_elapsed)
        if in_perfect:
            t_lbl = settings.font_tiny.render("ЖМИ СЕЙЧАС! (x2 БОНУС)", True, (25, 25, 30))
        else:
            t_lbl = settings.font_tiny.render(f"Жарится: {rem:.1f} сек", True, TEXT_COLOR)
    else:
        t_lbl = settings.font_tiny.render(f"Готово к жарке ({duration:.1f} сек)", True, (220, 225, 235))

    surface.blit(t_lbl, (bar_x + bar_w // 2 - t_lbl.get_width() // 2, bar_y + bar_h // 2 - t_lbl.get_height() // 2))

    # Статистика и бодрость повара под плитой
    stats_y = stove_y + stove_h + ss(8)
    energy_pct = int(state.chef_energy)
    energy_str = f"Бодрость: {energy_pct}%" if energy_pct >= 30 else f"Повар устал ({energy_pct}%)! Жми!"
    stats = settings.font_small.render(f"Порций: {state.total_cooked}  |  {energy_str}", True, (245, 235, 220))

    if in_perfect:
        hint_str = "ЗОЛОТАЯ ЗОНА — ЖМИ ДЛЯ x2!"
        hint_col = GOLD_COLOR
    elif state.is_cooking:
        hint_str = "Лови золотую зону на шкале!"
        hint_col = (255, 245, 220)
    else:
        hint_str = "Нажми на сковороду!"
        hint_col = (255, 245, 220)

    hint = settings.font_med.render(hint_str, True, hint_col)
    surface.blit(stats, (pan_x - stats.get_width() // 2, stats_y))
    surface.blit(hint, (pan_x - hint.get_width() // 2, stats_y + ss(20)))

    for ft in state.floating_texts:
        txt_surf = settings.font_big.render(ft[0], True, GOLD_COLOR)
        surface.blit(txt_surf, (int(ft[1]), int(ft[2])))

    surface.set_clip(None)
    return pygame.Rect(pan_x - ss(105), pan_cy - ss(105), ss(210), ss(210))


def get_node_screen_pos(node, area_cx, area_cy, cam_x, cam_y, zoom):
    step = ss(84) * zoom
    nx = int(area_cx + node["gx"] * step + cam_x)
    ny = int(area_cy + node["gy"] * step + cam_y)
    return nx, ny


def draw_wrapped_text(surface, text, font, color, x, y, max_width, line_height):
    words = text.split(" ")
    lines = []
    current_line = ""

    for word in words:
        test_line = f"{current_line} {word}".strip()
        if font.size(test_line)[0] <= max_width:
            current_line = test_line
        else:
            if current_line:
                lines.append(current_line)
            current_line = word
    if current_line:
        lines.append(current_line)

    for i, line in enumerate(lines[:2]):
        lbl = font.render(line, True, color)
        surface.blit(lbl, (x, y + i * line_height))


def draw_tech_tree_area(surface, state, area_rect):
    card_h = ss(132)
    tree_h = area_rect.h - card_h
    tree_rect = pygame.Rect(area_rect.x, area_rect.y, area_rect.w, tree_h)
    card_rect = pygame.Rect(area_rect.x, area_rect.y + tree_h, area_rect.w, card_h)

    pygame.draw.rect(surface, UI_BG, tree_rect)
    surface.set_clip(tree_rect)

    zoom = state.tree_zoom
    max_pan = ss(410) * zoom
    state.tree_cam_x = max(-max_pan, min(max_pan, state.tree_cam_x))
    state.tree_cam_y = max(-max_pan, min(max_pan, state.tree_cam_y))

    area_cx = tree_rect.centerx
    area_cy = tree_rect.centery

    for r in (ss(100), ss(190), ss(280), ss(370)):
        pygame.draw.circle(
            surface,
            (36, 42, 56),
            (int(area_cx + state.tree_cam_x), int(area_cy + state.tree_cam_y)),
            max(1, int(r * zoom)),
            1
        )

    for node in state.nodes:
        if node["parent"]:
            parent = state.get_node(node["parent"])
            x1, y1 = get_node_screen_pos(parent, area_cx, area_cy, state.tree_cam_x, state.tree_cam_y, zoom)
            x2, y2 = get_node_screen_pos(node, area_cx, area_cy, state.tree_cam_x, state.tree_cam_y, zoom)
            if parent["level"] > 0 and node["level"] > 0:
                line_col = LINE_ACTIVE
            elif parent["level"] > 0:
                line_col = (170, 140, 60)
            else:
                line_col = LINE_LOCKED
            pygame.draw.line(surface, line_col, (x1, y1), (x2, y2), max(1, int(ss(3) * zoom)))

    node_hitboxes = {}
    node_radius = max(12, int(ss(29) * zoom))
    node_font = get_scaled_tree_font(ss(11) * zoom)

    for node in state.nodes:
        nx, ny = get_node_screen_pos(node, area_cx, area_cy, state.tree_cam_x, state.tree_cam_y, zoom)
        if (
            tree_rect.top - node_radius <= ny <= tree_rect.bottom + node_radius
            and tree_rect.left - node_radius <= nx <= tree_rect.right + node_radius
        ):
            node_hitboxes[node["id"]] = (nx, ny, node_radius + ss(5))

        unlocked = state.is_node_unlocked(node)
        is_selected = (state.selected_node_id == node["id"])

        if node["level"] >= node["max_level"]:
            fill_col = NODE_MAXED
        elif node["level"] > 0:
            fill_col = NODE_UNLOCKED
        elif unlocked:
            fill_col = NODE_AVAILABLE
        else:
            fill_col = NODE_LOCKED

        if is_selected:
            pygame.draw.circle(surface, GOLD_COLOR, (nx, ny), node_radius + max(2, int(ss(4) * zoom)))

        pygame.draw.circle(surface, fill_col, (nx, ny), node_radius)
        border_col = (255, 255, 255) if unlocked else (95, 102, 118)
        pygame.draw.circle(surface, border_col, (nx, ny), node_radius, max(1, ss(2)))

        short_lbl = node_font.render(node["short"], True, TEXT_COLOR if unlocked else TEXT_MUTED)
        lvl_str = "MAX" if node["level"] >= node["max_level"] else f"{node['level']}/{node['max_level']}"
        lvl_lbl = node_font.render(lvl_str, True, GOLD_COLOR if node["level"] > 0 else TEXT_MUTED)

        surface.blit(short_lbl, (nx - short_lbl.get_width() // 2, ny - int(ss(12) * zoom)))
        surface.blit(lvl_lbl, (nx - lvl_lbl.get_width() // 2, ny + int(ss(2) * zoom)))

    btn_size = ss(32)
    margin = ss(10)
    zoom_in_rect = pygame.Rect(tree_rect.right - btn_size - margin, tree_rect.top + margin, btn_size, btn_size)
    zoom_out_rect = pygame.Rect(tree_rect.right - btn_size - margin, zoom_in_rect.bottom + ss(6), btn_size, btn_size)

    for rect, symbol in ((zoom_in_rect, "+"), (zoom_out_rect, "-")):
        pygame.draw.rect(surface, PANEL_DARK, rect, border_radius=ss(7))
        pygame.draw.rect(surface, (110, 120, 145), rect, 1, border_radius=ss(7))
        s_lbl = settings.font_med.render(symbol, True, TEXT_COLOR)
        surface.blit(s_lbl, (rect.centerx - s_lbl.get_width() // 2, rect.centery - s_lbl.get_height() // 2))

    zoom_pct = int(round(zoom * 100))
    drag_hint = settings.font_tiny.render(f"Тяни или меняй масштаб ({zoom_pct}%)", True, TEXT_MUTED)
    surface.blit(drag_hint, (tree_rect.x + ss(10), tree_rect.top + ss(8)))

    surface.set_clip(None)

    pygame.draw.rect(surface, CARD_BG, card_rect)
    pygame.draw.line(surface, (85, 95, 118), (card_rect.left, card_rect.top), (card_rect.right, card_rect.top), 2)

    sel = state.get_node(state.selected_node_id)
    buy_btn_rect = pygame.Rect(0, 0, 0, 0)

    if sel:
        unlocked = state.is_node_unlocked(sel)
        is_max = sel["level"] >= sel["max_level"]

        title = settings.font_med.render(f"{sel['name']}  [Ур. {sel['level']}/{sel['max_level']}]", True, GOLD_COLOR)
        surface.blit(title, (card_rect.x + ss(12), card_rect.y + ss(6)))

        draw_wrapped_text(
            surface,
            sel["desc"],
            settings.font_small,
            TEXT_COLOR,
            card_rect.x + ss(12),
            card_rect.y + ss(28),
            card_rect.w - ss(24),
            ss(16)
        )

        buy_btn_rect = pygame.Rect(card_rect.x + ss(12), card_rect.y + ss(74), card_rect.w - ss(24), ss(46))

        if not unlocked:
            parent = state.get_node(sel["parent"])
            btn_text = f"Закрыто (нужно: {parent['short']})"
            btn_col = BTN_DISABLED
        elif is_max:
            btn_text = "Изучено на максимум"
            btn_col = NODE_MAXED
        else:
            action = "Изучить" if sel["level"] == 0 else "Улучшить"
            btn_text = f"{action} за {sel['cost']} монет"
            btn_col = BTN_COLOR if state.coins >= sel["cost"] else BTN_DISABLED

        pygame.draw.rect(surface, btn_col, buy_btn_rect, border_radius=ss(8))
        pygame.draw.rect(surface, (255, 255, 255), buy_btn_rect, 1, border_radius=ss(8))

        b_lbl = settings.font_med.render(btn_text, True, TEXT_COLOR)
        surface.blit(b_lbl, (buy_btn_rect.centerx - b_lbl.get_width() // 2, buy_btn_rect.centery - b_lbl.get_height() // 2))

    return node_hitboxes, buy_btn_rect, zoom_in_rect, zoom_out_rect


def draw_finish_button(surface, rect, font):
    pygame.draw.rect(surface, (220, 160, 40), rect, border_radius=ss(7))
    pygame.draw.rect(surface, (255, 255, 255), rect, 1, border_radius=ss(7))

    f_lbl = font.render("ФИНАЛ", True, (25, 25, 30))
    star_r = ss(6)
    gap = ss(5)
    total_w = f_lbl.get_width() + gap + star_r * 2
    start_x = rect.centerx - total_w // 2

    surface.blit(f_lbl, (start_x, rect.centery - f_lbl.get_height() // 2))
    draw_star_icon(surface, start_x + f_lbl.get_width() + gap + star_r, rect.centery, star_r, (25, 25, 30))


def draw_bottom_hud(surface, state, hud_rect):
    pygame.draw.rect(surface, PANEL_DARK, hud_rect)
    pygame.draw.line(surface, (70, 78, 95), (hud_rect.left, hud_rect.top), (hud_rect.right, hud_rect.top), 2)

    finish_btn_rect = pygame.Rect(0, 0, 0, 0)
    goal, current, target = state.get_goal_progress()

    if settings.IS_LANDSCAPE:
        coins_txt = settings.font_big.render(f"Монеты: {state.coins}", True, GOLD_COLOR)
        rate_txt = settings.font_small.render(f"+{state.calculate_reward()} м. / {state.get_cook_duration()}с", True, (130, 230, 145))
        surface.blit(coins_txt, (hud_rect.x + ss(14), hud_rect.y + ss(8)))
        surface.blit(rate_txt, (hud_rect.x + ss(14), hud_rect.y + ss(36)))

        right_bound = hud_rect.right - ss(14)
        if state.ending_unlocked:
            btn_w = ss(112)
            finish_btn_rect = pygame.Rect(right_bound - btn_w, hud_rect.y + ss(12), btn_w, hud_rect.h - ss(24))
            draw_finish_button(surface, finish_btn_rect, settings.font_med)
            right_bound = finish_btn_rect.left - ss(14)

        goal_x = hud_rect.x + ss(210)
        goal_w = max(ss(120), right_bound - goal_x)

        if goal:
            g_text = settings.font_small.render(
                f"Цель: {goal['desc']} ({min(current, target)}/{target}) [+{goal['reward']} м.]",
                True, TEXT_COLOR
            )
            surface.blit(g_text, (goal_x, hud_rect.y + ss(10)))
            bar_y = hud_rect.y + ss(34)
            bar_h = ss(18)
            pygame.draw.rect(surface, GOAL_BAR_BG, (goal_x, bar_y, goal_w, bar_h), border_radius=ss(6))
            ratio = min(1.0, current / float(target))
            if ratio > 0:
                pygame.draw.rect(surface, GOAL_BAR_FILL, (goal_x + 2, bar_y + 2, int((goal_w - 4) * ratio), bar_h - 4), border_radius=ss(5))
        else:
            done_txt = settings.font_med.render("Все цели выполнены! Жми ФИНАЛ!", True, GOLD_COLOR)
            surface.blit(done_txt, (goal_x, hud_rect.y + ss(20)))
    else:
        coins_txt = settings.font_big.render(f"Монеты: {state.coins}", True, GOLD_COLOR)
        surface.blit(coins_txt, (hud_rect.x + ss(12), hud_rect.y + ss(8)))

        right_bound = hud_rect.right - ss(12)
        if state.ending_unlocked:
            btn_w = ss(98)
            finish_btn_rect = pygame.Rect(right_bound - btn_w, hud_rect.y + ss(6), btn_w, ss(28))
            draw_finish_button(surface, finish_btn_rect, settings.font_tiny)
            right_bound = finish_btn_rect.left - ss(8)

        rate_txt = settings.font_small.render(f"+{state.calculate_reward()}м/{state.get_cook_duration()}с", True, (130, 230, 145))
        surface.blit(rate_txt, (right_bound - rate_txt.get_width(), hud_rect.y + ss(12)))

        bar_x = hud_rect.x + ss(12)
        bar_w = hud_rect.w - ss(24)
        if goal:
            g_text = settings.font_small.render(
                f"Цель: {goal['desc']} ({min(current, target)}/{target}) [+{goal['reward']}м]",
                True, TEXT_COLOR
            )
            surface.blit(g_text, (bar_x, hud_rect.y + ss(38)))
            bar_y = hud_rect.y + ss(58)
            bar_h = ss(16)
            pygame.draw.rect(surface, GOAL_BAR_BG, (bar_x, bar_y, bar_w, bar_h), border_radius=ss(5))
            ratio = min(1.0, current / float(target))
            if ratio > 0:
                pygame.draw.rect(surface, GOAL_BAR_FILL, (bar_x + 2, bar_y + 2, int((bar_w - 4) * ratio), bar_h - 4), border_radius=ss(4))
        else:
            done_txt = settings.font_med.render("Все цели выполнены! Жми ФИНАЛ!", True, GOLD_COLOR)
            surface.blit(done_txt, (bar_x, hud_rect.y + ss(45)))

    return finish_btn_rect


def draw_bottom_tabs(surface, state, tab_rect):
    half_w = tab_rect.w // 2
    kitchen_rect = pygame.Rect(tab_rect.x, tab_rect.y, half_w, tab_rect.h)
    tree_rect = pygame.Rect(tab_rect.x + half_w, tab_rect.y, tab_rect.w - half_w, tab_rect.h)

    k_col = TAB_ACTIVE if state.active_tab == "kitchen" else TAB_INACTIVE
    t_col = TAB_ACTIVE if state.active_tab == "tree" else TAB_INACTIVE

    pygame.draw.rect(surface, k_col, kitchen_rect)
    pygame.draw.rect(surface, t_col, tree_rect)
    pygame.draw.line(surface, (20, 24, 32), (tab_rect.left, tab_rect.top), (tab_rect.right, tab_rect.top), 2)
    pygame.draw.line(surface, (20, 24, 32), (half_w, tab_rect.top), (half_w, tab_rect.bottom), 2)

    k_txt = settings.font_big.render("Кухня", True, TEXT_COLOR)
    t_txt = settings.font_big.render("Дерево", True, TEXT_COLOR)

    surface.blit(k_txt, (kitchen_rect.centerx - k_txt.get_width() // 2, kitchen_rect.centery - k_txt.get_height() // 2))
    surface.blit(t_txt, (tree_rect.centerx - t_txt.get_width() // 2, tree_rect.centery - t_txt.get_height() // 2))

    if any(state.can_upgrade_node(n) for n in state.nodes) and state.active_tab != "tree":
        pygame.draw.circle(surface, GOLD_COLOR, (tree_rect.right - ss(22), tree_rect.top + ss(16)), ss(6))

    return kitchen_rect, tree_rect


def draw_ending_screen(surface, state):
    overlay = pygame.Surface((settings.WIDTH, settings.HEIGHT), pygame.SRCALPHA)
    overlay.fill((15, 18, 26, 238))
    surface.blit(overlay, (0, 0))

    ending = ENDINGS[state.active_ending]
    accent = ending["color"]

    if settings.IS_LANDSCAPE:
        card_w = min(ss(540), settings.WIDTH - ss(48))
        card_h = min(ss(380), settings.HEIGHT - ss(44))
    else:
        card_w = settings.WIDTH - ss(40)
        card_h = min(ss(470), settings.HEIGHT - ss(90))

    card_x = (settings.WIDTH - card_w) // 2
    card_y = settings.HEIGHT - card_h - ss(22)

    pygame.draw.rect(surface, CARD_BG, (card_x, card_y, card_w, card_h), border_radius=ss(16))
    pygame.draw.rect(surface, accent, (card_x, card_y, card_w, card_h), 3, border_radius=ss(16))

    sub_lbl = settings.font_small.render(ending["subtitle"].upper(), True, accent)
    surface.blit(sub_lbl, (card_x + (card_w - sub_lbl.get_width()) // 2, card_y + ss(18)))

    title_lbl = settings.font_big.render(ending["title"], True, TEXT_COLOR)
    surface.blit(title_lbl, (card_x + (card_w - title_lbl.get_width()) // 2, card_y + ss(42)))

    words = ending["desc"].split(" ")
    lines, cur = [], ""
    for w in words:
        test = f"{cur} {w}".strip()
        if settings.font_small.size(test)[0] <= card_w - ss(36):
            cur = test
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)

    for i, line in enumerate(lines):
        l_surf = settings.font_small.render(line, True, TEXT_MUTED)
        surface.blit(l_surf, (card_x + (card_w - l_surf.get_width()) // 2, card_y + ss(80) + i * ss(19)))

    stat_y = card_y + ss(155)
    pygame.draw.line(surface, (75, 85, 105), (card_x + ss(20), stat_y - ss(10)), (card_x + card_w - ss(20), stat_y - ss(10)), 1)

    mins = int(state.play_time // 60)
    secs = int(state.play_time % 60)
    stats_list = [
        f"Пожарено порций: {state.total_cooked}   |   Время: {mins:02d}:{secs:02d}",
        f"Всего заработано: {state.total_coins_earned} м.   |   Технологий: {state.get_unlocked_tech_count()}/{len(state.nodes)}",
    ]
    for i, st in enumerate(stats_list):
        s_surf = settings.font_small.render(st, True, TEXT_COLOR)
        surface.blit(s_surf, (card_x + (card_w - s_surf.get_width()) // 2, stat_y + i * ss(24)))

    btn_h = ss(44)
    if settings.IS_LANDSCAPE:
        half_btn_w = (card_w - ss(52)) // 2
        cont_rect = pygame.Rect(card_x + ss(20), card_y + card_h - btn_h - ss(18), half_btn_w, btn_h)
        restart_rect = pygame.Rect(cont_rect.right + ss(12), card_y + card_h - btn_h - ss(18), half_btn_w, btn_h)
    else:
        cont_rect = pygame.Rect(card_x + ss(20), card_y + card_h - btn_h * 2 - ss(28), card_w - ss(40), btn_h)
        restart_rect = pygame.Rect(card_x + ss(20), card_y + card_h - btn_h - ss(16), card_w - ss(40), btn_h)

    pygame.draw.rect(surface, BTN_COLOR, cont_rect, border_radius=ss(10))
    pygame.draw.rect(surface, (255, 255, 255), cont_rect, 1, border_radius=ss(10))
    c_lbl = settings.font_med.render("Продолжить игру", True, TEXT_COLOR)
    surface.blit(c_lbl, (cont_rect.centerx - c_lbl.get_width() // 2, cont_rect.centery - c_lbl.get_height() // 2))

    pygame.draw.rect(surface, (185, 75, 75), restart_rect, border_radius=ss(10))
    pygame.draw.rect(surface, (255, 255, 255), restart_rect, 1, border_radius=ss(10))
    r_lbl = settings.font_med.render("Начать заново", True, TEXT_COLOR)
    surface.blit(r_lbl, (restart_rect.centerx - r_lbl.get_width() // 2, restart_rect.centery - r_lbl.get_height() // 2))

    return cont_rect, restart_rect
