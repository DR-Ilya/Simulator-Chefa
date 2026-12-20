import copy
import math
import random
from data import GOALS, UPGRADES_CONFIG
from settings import PAN_X, PAN_Y, ss


class GameState:
    def __init__(self):
        self.coins = 0
        self.total_cooked = 0
        self.cook_progress = 0.0
        self.is_cooking = False

        # Вкладки: "kitchen" (Кухня) или "shop" (Прокачка)
        self.active_tab = "kitchen"
        self.shop_scroll_y = 0

        # Копируем стартовые параметры прокачек
        self.upgrades = copy.deepcopy(UPGRADES_CONFIG)
        self.goal_index = 0

        self.floating_texts = []
        self.toppings_coords = []

    def get_upgrade(self, upg_id):
        for u in self.upgrades:
            if u["id"] == upg_id:
                return u
        return None

    def get_total_upgrade_levels(self):
        return sum(u["level"] for u in self.upgrades)

    def calculate_reward(self):
        base = 0
        flat = 0
        mult = 1.0
        for u in self.upgrades:
            if u["type"] == "base":
                base += u["level"] * u["value"]
            elif u["type"] == "flat":
                flat += u["level"] * u["value"]
            elif u["type"] == "mult":
                mult += u["level"] * u["value"]
        return int((base + flat) * mult)

    def get_speed_multiplier(self):
        bonus = 0.0
        for u in self.upgrades:
            if u["type"] == "speed":
                # Учитываем базовый 1 уровень конфорки как стартовый
                effective_lvl = u["level"] - 1 if u["id"] == "stove" else u["level"]
                bonus += max(0, effective_lvl) * u["value"]
        return 1.0 + bonus

    def get_auto_speed(self):
        speed = 0.0
        for u in self.upgrades:
            if u["type"] == "auto":
                speed += u["level"] * u["value"]
        return speed * self.get_speed_multiplier()

    def generate_toppings(self):
        self.toppings_coords = []
        spices_lvl = self.get_upgrade("spices")["level"]
        veggies_lvl = self.get_upgrade("veggies")["level"]
        bacon_lvl = self.get_upgrade("bacon")["level"]

        for _ in range(spices_lvl * 8):
            ang = random.uniform(0, 2 * math.pi)
            dist = random.uniform(ss(8), ss(55))
            self.toppings_coords.append(("spice", PAN_X + math.cos(ang) * dist, PAN_Y + math.sin(ang) * dist))

        for _ in range(veggies_lvl * 3):
            ang = random.uniform(0, 2 * math.pi)
            dist = random.uniform(ss(12), ss(50))
            col = (220, 50, 40) if random.random() > 0.5 else (60, 180, 75)
            self.toppings_coords.append(("veggie", PAN_X + math.cos(ang) * dist, PAN_Y + math.sin(ang) * dist, col))

        for _ in range(bacon_lvl * 2):
            ang = random.uniform(0, 2 * math.pi)
            dist = random.uniform(ss(10), ss(45))
            self.toppings_coords.append(("bacon", PAN_X + math.cos(ang) * dist, PAN_Y + math.sin(ang) * dist))

    def tap_pan(self):
        if self.cook_progress == 0:
            self.generate_toppings()
        self.cook_progress += 18.0 * self.get_speed_multiplier()
        self.is_cooking = True

    def buy_upgrade(self, upg_id):
        upg = self.get_upgrade(upg_id)
        if upg and self.coins >= upg["cost"]:
            self.coins -= upg["cost"]
            upg["level"] += 1
            upg["cost"] = int(upg["cost"] * upg["cost_mult"])
            self.generate_toppings()
            self.check_goals()

    def get_goal_progress(self):
        if self.goal_index >= len(GOALS):
            return None, 1, 1
        goal = GOALS[self.goal_index]
        if goal["type"] == "coins":
            current = self.coins
        elif goal["type"] == "cooked":
            current = self.total_cooked
        else:
            current = self.get_total_upgrade_levels()
        return goal, current, goal["target"]

    def check_goals(self):
        while self.goal_index < len(GOALS):
            goal, current, target = self.get_goal_progress()
            if current >= target:
                self.coins += goal["reward"]
                self.floating_texts.append([f"Цель! +{goal['reward']}", PAN_X - ss(55), PAN_Y - ss(60), 1.6])
                self.goal_index += 1
            else:
                break

    def update(self, dt):
        auto_spd = self.get_auto_speed()
        if auto_spd > 0:
            if self.cook_progress == 0:
                self.generate_toppings()
            self.cook_progress += auto_spd * dt

        if self.cook_progress >= 100.0:
            reward = self.calculate_reward()
            self.coins += reward
            self.total_cooked += 1
            self.cook_progress = 0.0
            self.floating_texts.append([f"+{reward}", PAN_X - ss(20), PAN_Y - ss(30), 1.0])
            self.check_goals()

        for ft in self.floating_texts[:]:
            ft[2] -= ss(40) * dt
            ft[3] -= dt
            if ft[3] <= 0:
                self.floating_texts.remove(ft)
