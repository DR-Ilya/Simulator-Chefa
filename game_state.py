import copy
import json
import math
import os
import random
import settings
from data import GOALS, TECH_TREE_CONFIG

SAVE_FILE = "save_data.json"


class GameState:
    def __init__(self):
        self.reset(clear_save=False)
        self.load()

    def reset(self, clear_save=True):
        self.coins = 0
        self.total_coins_earned = 0
        self.total_cooked = 0
        self.play_time = 0.0

        self.is_cooking = False
        self.cook_elapsed = 0.0
        self.stir_anim = 0.0

        self.active_tab = "kitchen"
        self.tree_cam_x = 0.0
        self.tree_cam_y = 0.0
        self.tree_zoom = 1.0
        self.selected_node_id = "root"

        self.nodes = copy.deepcopy(TECH_TREE_CONFIG)
        self.goal_index = 0

        self.ending_unlocked = False
        self.active_ending = None

        self.floating_texts = []
        self.toppings_coords = []

        if clear_save:
            self.save()

    def save(self):
        data = {
            "coins": self.coins,
            "total_coins_earned": self.total_coins_earned,
            "total_cooked": self.total_cooked,
            "play_time": self.play_time,
            "goal_index": self.goal_index,
            "ending_unlocked": self.ending_unlocked,
            "selected_node_id": self.selected_node_id,
            "tree_zoom": self.tree_zoom,
            "nodes": {
                n["id"]: {"level": n["level"], "cost": n["cost"]}
                for n in self.nodes
            },
        }
        try:
            with open(SAVE_FILE, "w", encoding="utf-8") as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
        except Exception:
            pass

    def load(self):
        if not os.path.exists(SAVE_FILE):
            return
        try:
            with open(SAVE_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)

            self.coins = data.get("coins", 0)
            self.total_coins_earned = data.get("total_coins_earned", 0)
            self.total_cooked = data.get("total_cooked", 0)
            self.play_time = data.get("play_time", 0.0)
            self.goal_index = data.get("goal_index", 0)
            self.ending_unlocked = data.get("ending_unlocked", False)
            self.selected_node_id = data.get("selected_node_id", "root")
            self.tree_zoom = data.get("tree_zoom", 1.0)

            saved_nodes = data.get("nodes", {})
            for n in self.nodes:
                if n["id"] in saved_nodes:
                    n["level"] = saved_nodes[n["id"]].get("level", n["level"])
                    n["cost"] = saved_nodes[n["id"]].get("cost", n["cost"])
        except Exception:
            pass

    def get_node(self, node_id):
        for n in self.nodes:
            if n["id"] == node_id:
                return n
        return None

    def is_node_unlocked(self, node):
        if node["parent"] is None:
            return True
        parent = self.get_node(node["parent"])
        return parent is not None and parent["level"] > 0

    def can_upgrade_node(self, node):
        if not self.is_node_unlocked(node):
            return False
        if node["level"] >= node["max_level"]:
            return False
        return self.coins >= node["cost"]

    def get_unlocked_tech_count(self):
        return sum(1 for n in self.nodes if n["level"] > 0)

    def get_cook_duration(self):
        duration = 4.0
        speed_mult = 1.0
        for n in self.nodes:
            if n["level"] > 0:
                if n["type"] == "cook_time":
                    duration -= n["level"] * n["value"]
                elif n["type"] == "auto_speed":
                    speed_mult += n["level"] * n["value"]
                elif n["id"] == "sous_chef":
                    speed_mult += n["level"] * 0.10
        duration = duration / speed_mult
        return max(0.8, round(duration, 2))

    def has_auto_start(self):
        node = self.get_node("auto_timer")
        return node is not None and node["level"] > 0

    def calculate_reward(self):
        base = 2
        flat = 0
        mult = 1.0
        for n in self.nodes:
            if n["level"] > 0:
                if n["type"] == "base":
                    base += n["level"] * n["value"]
                elif n["type"] == "flat":
                    flat += n["level"] * n["value"]
                elif n["type"] == "mult":
                    mult += n["level"] * n["value"]
        return int((base + flat) * mult)

    def determine_ending(self):
        if self.get_unlocked_tech_count() >= len(self.nodes):
            return "true"

        gourmet_ids = ["more_eggs", "veggies", "bacon", "cheese", "truffle", "spices", "sauces", "plating", "gourmet"]
        speed_ids = ["cast_pan", "gas_stove", "lid", "induction"]
        auto_ids = ["auto_timer", "assistant", "sous_chef"]

        gourmet_score = sum(self.get_node(i)["level"] for i in gourmet_ids)
        speed_score = sum(self.get_node(i)["level"] for i in speed_ids) * 2
        auto_score = sum(self.get_node(i)["level"] for i in auto_ids) * 2

        scores = {
            "gourmet": gourmet_score,
            "speed": speed_score,
            "auto": auto_score,
        }
        return max(scores, key=scores.get)

    def trigger_ending(self):
        self.active_ending = self.determine_ending()
        self.save()

    def generate_toppings(self):
        self.toppings_coords = []
        spices_lvl = self.get_node("spices")["level"]
        veggies_lvl = self.get_node("veggies")["level"]
        bacon_lvl = self.get_node("bacon")["level"]
        cheese_lvl = self.get_node("cheese")["level"]

        px, py = settings.PAN_X, settings.PAN_Y

        for _ in range(spices_lvl * 7):
            ang = random.uniform(0, 2 * math.pi)
            dist = random.uniform(settings.ss(8), settings.ss(58))
            self.toppings_coords.append(("spice", px + math.cos(ang) * dist, py + math.sin(ang) * dist))

        for _ in range(veggies_lvl * 3):
            ang = random.uniform(0, 2 * math.pi)
            dist = random.uniform(settings.ss(12), settings.ss(52))
            col = (220, 50, 40) if random.random() > 0.5 else (60, 180, 75)
            self.toppings_coords.append(("veggie", px + math.cos(ang) * dist, py + math.sin(ang) * dist, col))

        for _ in range(bacon_lvl * 2):
            ang = random.uniform(0, 2 * math.pi)
            dist = random.uniform(settings.ss(10), settings.ss(46))
            self.toppings_coords.append(("bacon", px + math.cos(ang) * dist, py + math.sin(ang) * dist))

        for _ in range(cheese_lvl * 5):
            ang = random.uniform(0, 2 * math.pi)
            dist = random.uniform(settings.ss(8), settings.ss(50))
            self.toppings_coords.append(("cheese", px + math.cos(ang) * dist, py + math.sin(ang) * dist))

    def start_cooking(self):
        if not self.is_cooking:
            self.is_cooking = True
            self.cook_elapsed = 0.0
            self.generate_toppings()

    def tap_pan(self):
        if not self.is_cooking:
            self.start_cooking()
            self.stir_anim = 0.25
        else:
            self.cook_elapsed += 0.12
            self.stir_anim = 0.20

    def upgrade_node(self, node_id):
        node = self.get_node(node_id)
        if node and self.can_upgrade_node(node):
            self.coins -= node["cost"]
            node["level"] += 1
            if node["level"] < node["max_level"]:
                node["cost"] = int(node["cost"] * node["cost_mult"])
            self.generate_toppings()
            self.check_goals()
            self.save()

    def get_goal_progress(self):
        if self.goal_index >= len(GOALS):
            return None, 1, 1
        goal = GOALS[self.goal_index]
        if goal["type"] == "coins":
            current = self.coins
        elif goal["type"] == "cooked":
            current = self.total_cooked
        else:
            current = self.get_unlocked_tech_count()
        return goal, current, goal["target"]

    def check_goals(self):
        while self.goal_index < len(GOALS):
            goal, current, target = self.get_goal_progress()
            if current >= target:
                self.coins += goal["reward"]
                self.total_coins_earned += goal["reward"]
                self.floating_texts.append([f"Цель! +{goal['reward']}", settings.PAN_X - settings.ss(55), settings.PAN_Y - settings.ss(65), 1.8])
                self.goal_index += 1
            else:
                break

        if not self.ending_unlocked and (self.goal_index >= 6 or self.get_unlocked_tech_count() >= 10):
            self.ending_unlocked = True

    def change_tree_zoom(self, delta):
        self.tree_zoom = max(0.55, min(1.6, round(self.tree_zoom + delta, 3)))

    def update(self, dt):
        if self.active_ending is not None:
            return

        self.play_time += dt

        if self.stir_anim > 0:
            self.stir_anim = max(0.0, self.stir_anim - dt)

        if not self.is_cooking and self.has_auto_start():
            self.start_cooking()

        if self.is_cooking:
            self.cook_elapsed += dt
            duration = self.get_cook_duration()
            if self.cook_elapsed >= duration:
                reward = self.calculate_reward()
                self.coins += reward
                self.total_coins_earned += reward
                self.total_cooked += 1
                self.is_cooking = False
                self.cook_elapsed = 0.0
                self.floating_texts.append([f"+{reward}", settings.PAN_X - settings.ss(22), settings.PAN_Y - settings.ss(30), 1.2])
                self.check_goals()
                self.save()

        for ft in self.floating_texts[:]:
            ft[2] -= settings.ss(35) * dt
            ft[3] -= dt
            if ft[3] <= 0:
                self.floating_texts.remove(ft)
