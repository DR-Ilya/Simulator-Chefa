import pygame
import settings
from game_state import GameState
from ui import draw_top_hud, draw_kitchen_tab, draw_shop_tab, draw_bottom_tabs

# Флаг RESIZABLE позволяет тянуть края окна на ПК
screen = pygame.display.set_mode((settings.WIDTH, settings.HEIGHT), pygame.RESIZABLE)
pygame.display.set_caption("Симулятор Шефа: Яичница")
clock = pygame.time.Clock()

state = GameState()
running = True

dragging = False
drag_start_y = 0
drag_moved = False

pan_rect = pygame.Rect(0, 0, 0, 0)
shop_btn_rects = {}
kitchen_tab_rect = pygame.Rect(0, 0, 0, 0)
shop_tab_rect = pygame.Rect(0, 0, 0, 0)


def handle_click(mx, my):
    if kitchen_tab_rect.collidepoint(mx, my):
        state.active_tab = "kitchen"
        return
    if shop_tab_rect.collidepoint(mx, my):
        state.active_tab = "shop"
        return

    if state.active_tab == "kitchen":
        if pan_rect.collidepoint(mx, my):
            state.tap_pan()
    elif state.active_tab == "shop":
        for upg_id, rect in shop_btn_rects.items():
            if rect.collidepoint(mx, my):
                state.buy_upgrade(upg_id)
                break


while running:
    dt = clock.tick(60) / 1000.0
    state.is_cooking = False

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        # Обработка изменения размера окна мышкой на ПК
        elif event.type == pygame.VIDEORESIZE:
            settings.update_dimensions(event.w, event.h)
            screen = pygame.display.set_mode((settings.WIDTH, settings.HEIGHT), pygame.RESIZABLE)
            state.generate_toppings()

        elif event.type == pygame.MOUSEWHEEL and state.active_tab == "shop":
            state.shop_scroll_y += event.y * settings.sy(30)

        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            dragging = True
            drag_start_y = event.pos[1]
            drag_moved = False

        elif event.type == pygame.MOUSEMOTION and dragging:
            dy = event.pos[1] - drag_start_y
            if abs(dy) > 8:
                drag_moved = True
            if state.active_tab == "shop" and drag_moved:
                state.shop_scroll_y += dy
                drag_start_y = event.pos[1]

        elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:
            if not drag_moved:
                handle_click(event.pos[0], event.pos[1])
            dragging = False

    state.update(dt)

    draw_top_hud(screen, state)
    if state.active_tab == "kitchen":
        pan_rect = draw_kitchen_tab(screen, state)
    else:
        shop_btn_rects = draw_shop_tab(screen, state)
    kitchen_tab_rect, shop_tab_rect = draw_bottom_tabs(screen, state)

    pygame.display.flip()

pygame.quit()
