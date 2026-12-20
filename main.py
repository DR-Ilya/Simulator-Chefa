import math
import pygame
import settings
from game_state import GameState
from ui import (
    get_layout,
    draw_safe_top_bar,
    draw_kitchen_area,
    draw_tech_tree_area,
    draw_bottom_hud,
    draw_bottom_tabs,
    draw_ending_screen,
)

screen = pygame.display.set_mode((settings.WIDTH, settings.HEIGHT), pygame.RESIZABLE)
pygame.display.set_caption("Симулятор Шефа: Яичница")
clock = pygame.time.Clock()

state = GameState()
running = True

dragging = False
drag_last_x = 0
drag_last_y = 0
drag_moved = False

# Состояние мультитача для зума щипком (pinch-to-zoom)
active_fingers = {}
pinch_prev_dist = None
was_pinching = False

pan_rect = pygame.Rect(0, 0, 0, 0)
node_hitboxes = {}
buy_btn_rect = pygame.Rect(0, 0, 0, 0)
zoom_in_rect = pygame.Rect(0, 0, 0, 0)
zoom_out_rect = pygame.Rect(0, 0, 0, 0)
kitchen_tab_rect = pygame.Rect(0, 0, 0, 0)
tree_tab_rect = pygame.Rect(0, 0, 0, 0)
finish_btn_rect = pygame.Rect(0, 0, 0, 0)
cont_btn_rect = pygame.Rect(0, 0, 0, 0)
restart_btn_rect = pygame.Rect(0, 0, 0, 0)


def handle_click(mx, my):
    if state.active_ending is not None:
        if cont_btn_rect.collidepoint(mx, my):
            state.active_ending = None
        elif restart_btn_rect.collidepoint(mx, my):
            state.reset(clear_save=True)
        return

    if finish_btn_rect.collidepoint(mx, my):
        state.trigger_ending()
        return

    if not settings.IS_LANDSCAPE:
        if kitchen_tab_rect.collidepoint(mx, my):
            state.active_tab = "kitchen"
            return
        if tree_tab_rect.collidepoint(mx, my):
            state.active_tab = "tree"
            return

    if settings.IS_LANDSCAPE or state.active_tab == "kitchen":
        if pan_rect.collidepoint(mx, my):
            state.tap_pan()
            return

    if settings.IS_LANDSCAPE or state.active_tab == "tree":
        if zoom_in_rect.collidepoint(mx, my):
            state.change_tree_zoom(0.15)
            return
        if zoom_out_rect.collidepoint(mx, my):
            state.change_tree_zoom(-0.15)
            return

        if buy_btn_rect.collidepoint(mx, my):
            state.upgrade_node(state.selected_node_id)
            return

        for node_id, (nx, ny, radius) in node_hitboxes.items():
            if math.hypot(mx - nx, my - ny) <= radius:
                state.selected_node_id = node_id
                return


while running:
    dt = clock.tick(60) / 1000.0

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            state.save()
            running = False

        elif event.type == pygame.APP_WILLENTERBACKGROUND or event.type == pygame.APP_DIDENTERBACKGROUND:
            state.save()

        elif event.type == pygame.VIDEORESIZE:
            state.save()
            settings.update_dimensions(event.w, event.h)
            state.generate_toppings()

        elif event.type == pygame.FINGERDOWN:
            fx = event.x * settings.WIDTH
            fy = event.y * settings.HEIGHT
            active_fingers[event.finger_id] = (fx, fy)
            if len(active_fingers) == 2:
                pts = list(active_fingers.values())
                pinch_prev_dist = math.hypot(pts[0][0] - pts[1][0], pts[0][1] - pts[1][1])
                was_pinching = True
                dragging = False

        elif event.type == pygame.FINGERMOTION:
            if event.finger_id in active_fingers:
                active_fingers[event.finger_id] = (event.x * settings.WIDTH, event.y * settings.HEIGHT)
            if len(active_fingers) >= 2 and pinch_prev_dist is not None:
                pts = list(active_fingers.values())
                new_dist = math.hypot(pts[0][0] - pts[1][0], pts[0][1] - pts[1][1])
                can_zoom_tree = settings.IS_LANDSCAPE or state.active_tab == "tree"
                if can_zoom_tree and state.active_ending is None and pinch_prev_dist > 10:
                    delta_zoom = (new_dist - pinch_prev_dist) / (settings.WIDTH * 0.45)
                    state.change_tree_zoom(delta_zoom)
                pinch_prev_dist = new_dist

        elif event.type == pygame.FINGERUP:
            active_fingers.pop(event.finger_id, None)
            if len(active_fingers) < 2:
                pinch_prev_dist = None
            if len(active_fingers) == 0:
                was_pinching = False

        elif event.type == pygame.MOUSEWHEEL:
            if state.active_ending is None:
                mx, my = pygame.mouse.get_pos()
                if settings.IS_LANDSCAPE:
                    cur_layout = get_layout()
                    if cur_layout["tree_area_rect"].collidepoint(mx, my):
                        state.change_tree_zoom(event.y * 0.12)
                elif state.active_tab == "tree":
                    state.change_tree_zoom(event.y * 0.12)

        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if len(active_fingers) < 2:
                dragging = True
                drag_last_x, drag_last_y = event.pos
                drag_moved = False

        elif event.type == pygame.MOUSEMOTION and dragging and len(active_fingers) < 2:
            dx = event.pos[0] - drag_last_x
            dy = event.pos[1] - drag_last_y
            if math.hypot(dx, dy) > 6:
                drag_moved = True
            can_pan_tree = settings.IS_LANDSCAPE or state.active_tab == "tree"
            if can_pan_tree and state.active_ending is None and drag_moved:
                cur_layout = get_layout()
                if not settings.IS_LANDSCAPE or cur_layout["tree_area_rect"].collidepoint(event.pos):
                    state.tree_cam_x += dx
                    state.tree_cam_y += dy
                    drag_last_x, drag_last_y = event.pos

        elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:
            if not drag_moved and not was_pinching and len(active_fingers) <= 1:
                handle_click(event.pos[0], event.pos[1])
            dragging = False

    state.update(dt)

    # Получаем разметку ПОСЛЕ обработки события VIDEORESIZE, чтобы layout и IS_LANDSCAPE всегда совпадали
    layout = get_layout()
    draw_safe_top_bar(screen, layout["top_safe"])

    if settings.IS_LANDSCAPE:
        pan_rect = draw_kitchen_area(screen, state, layout["kitchen_rect"])
        node_hitboxes, buy_btn_rect, zoom_in_rect, zoom_out_rect = draw_tech_tree_area(screen, state, layout["tree_area_rect"])
        pygame.draw.line(
            screen,
            (60, 68, 84),
            (layout["tree_area_rect"].left, layout["top_safe"]),
            (layout["tree_area_rect"].left, layout["bottom_y"]),
            2,
        )
        finish_btn_rect = draw_bottom_hud(screen, state, layout["hud_rect"])
        kitchen_tab_rect = pygame.Rect(0, 0, 0, 0)
        tree_tab_rect = pygame.Rect(0, 0, 0, 0)
    else:
        if state.active_tab == "kitchen":
            pan_rect = draw_kitchen_area(screen, state, layout["kitchen_rect"])
        else:
            node_hitboxes, buy_btn_rect, zoom_in_rect, zoom_out_rect = draw_tech_tree_area(screen, state, layout["tree_area_rect"])
        finish_btn_rect = draw_bottom_hud(screen, state, layout["hud_rect"])
        kitchen_tab_rect, tree_tab_rect = draw_bottom_tabs(screen, state, layout["tab_rect"])

    if state.active_ending is not None:
        cont_btn_rect, restart_btn_rect = draw_ending_screen(screen, state)

    pygame.display.flip()

pygame.quit()
