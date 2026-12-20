# Последовательные долгосрочные цели (12 этапов)
GOALS = [
    {"desc": "Пожарить 8 порций яичницы", "type": "cooked", "target": 8, "reward": 20},
    {"desc": "Открыть 3 технологии", "type": "techs", "target": 3, "reward": 45},
    {"desc": "Накопить 250 монет", "type": "coins", "target": 250, "reward": 80},
    {"desc": "Пожарить 35 порций", "type": "cooked", "target": 35, "reward": 180},
    {"desc": "Открыть 7 технологий", "type": "techs", "target": 7, "reward": 350},
    {"desc": "Накопить 1 500 монет", "type": "coins", "target": 1500, "reward": 600},
    {"desc": "Пожарить 100 порций", "type": "cooked", "target": 100, "reward": 1200},
    {"desc": "Открыть 13 технологий", "type": "techs", "target": 13, "reward": 2500},
    {"desc": "Накопить 8 000 монет", "type": "coins", "target": 8000, "reward": 4000},
    {"desc": "Пожарить 250 порций", "type": "cooked", "target": 250, "reward": 7500},
    {"desc": "Накопить 25 000 монет", "type": "coins", "target": 25000, "reward": 15000},
    {"desc": "Открыть все технологии (23 шт.)", "type": "techs", "target": 23, "reward": 50000},
]

# Узлы дерева технологий (23 узла)
TECH_TREE_CONFIG = [
    # --- ЦЕНТР (КОРЕНЬ) ---
    {
        "id": "root",
        "parent": None,
        "gx": 0.0, "gy": 0.0,
        "short": "Кухня",
        "name": "Базовая кухня",
        "desc": "Основа вашего дела. +2 монеты к базовой цене за уровень.",
        "type": "base", "value": 2,
        "level": 1, "max_level": 12,
        "cost": 25, "cost_mult": 1.85,
        "color": (120, 140, 170)
    },

    # --- ВЕТКА ВВЕРХ: ИНГРЕДИЕНТЫ ---
    {
        "id": "more_eggs",
        "parent": "root",
        "gx": 0.0, "gy": -1.2,
        "short": "Яйца+",
        "name": "Отборные яйца",
        "desc": "Больше желтков на сковороде! +5 к базовой цене за уровень.",
        "type": "base", "value": 5,
        "level": 0, "max_level": 10,
        "cost": 40, "cost_mult": 1.9,
        "color": (235, 185, 50)
    },
    {
        "id": "veggies",
        "parent": "more_eggs",
        "gx": -0.85, "gy": -2.2,
        "short": "Овощи",
        "name": "Свежие овощи",
        "desc": "Томаты и зелень. +12 монет к каждой порции за уровень.",
        "type": "flat", "value": 12,
        "level": 0, "max_level": 8,
        "cost": 95, "cost_mult": 1.95,
        "color": (75, 185, 95)
    },
    {
        "id": "bacon",
        "parent": "more_eggs",
        "gx": 0.85, "gy": -2.2,
        "short": "Бекон",
        "name": "Хрустящий бекон",
        "desc": "Поджаристые ломтики. +25 монет к порции за уровень.",
        "type": "flat", "value": 25,
        "level": 0, "max_level": 8,
        "cost": 220, "cost_mult": 2.0,
        "color": (210, 85, 80)
    },
    {
        "id": "cheese",
        "parent": "veggies",
        "gx": -1.1, "gy": -3.3,
        "short": "Сыр",
        "name": "Тёртый пармезан",
        "desc": "Тягучий сыр сверху. +20% к итоговой цене блюда за уровень.",
        "type": "mult", "value": 0.20,
        "level": 0, "max_level": 6,
        "cost": 550, "cost_mult": 2.15,
        "color": (245, 210, 90)
    },
    {
        "id": "truffle",
        "parent": "bacon",
        "gx": 1.1, "gy": -3.3,
        "short": "Трюфель",
        "name": "Трюфельное масло",
        "desc": "Редкий деликатес. +35% к итоговой цене блюда за уровень.",
        "type": "mult", "value": 0.35,
        "level": 0, "max_level": 5,
        "cost": 1400, "cost_mult": 2.3,
        "color": (165, 120, 195)
    },
    {
        "id": "wagyu",
        "parent": "cheese",
        "gx": -0.65, "gy": -4.4,
        "short": "Вагю",
        "name": "Мраморная говядина",
        "desc": "Премиум-ломтики. +120 монет к базовой стоимости за уровень.",
        "type": "flat", "value": 120,
        "level": 0, "max_level": 5,
        "cost": 3800, "cost_mult": 2.4,
        "color": (190, 60, 75)
    },
    {
        "id": "caviar",
        "parent": "truffle",
        "gx": 0.65, "gy": -4.4,
        "short": "Икра",
        "name": "Чёрная икра",
        "desc": "Роскошь для гурманов. +60% к итоговой цене за уровень.",
        "type": "mult", "value": 0.60,
        "level": 0, "max_level": 4,
        "cost": 9500, "cost_mult": 2.5,
        "color": (70, 85, 110)
    },

    # --- ВЕТКА ВПРАВО: ОБОРУДОВАНИЕ ---
    {
        "id": "cast_pan",
        "parent": "root",
        "gx": 1.2, "gy": 0.0,
        "short": "Чугун",
        "name": "Чугунная сковорода",
        "desc": "Лучше держит жар. Сокращает время жарки на 0.40 сек.",
        "type": "cook_time", "value": 0.40,
        "level": 0, "max_level": 5,
        "cost": 55, "cost_mult": 2.15,
        "color": (110, 130, 155)
    },
    {
        "id": "gas_stove",
        "parent": "cast_pan",
        "gx": 2.2, "gy": -0.75,
        "short": "Газ+",
        "name": "Турбо-конфорка",
        "desc": "Мощное пламя. Сокращает время жарки на 0.35 сек.",
        "type": "cook_time", "value": 0.35,
        "level": 0, "max_level": 4,
        "cost": 210, "cost_mult": 2.25,
        "color": (235, 110, 55)
    },
    {
        "id": "lid",
        "parent": "cast_pan",
        "gx": 2.2, "gy": 0.75,
        "short": "Крышка",
        "name": "Стеклянная крышка",
        "desc": "Расширяет зону идеальной прожарки и ускоряет на 0.25 сек.",
        "type": "perfect_zone", "value": 0.04,
        "level": 0, "max_level": 4,
        "cost": 280, "cost_mult": 2.25,
        "color": (95, 180, 210)
    },
    {
        "id": "induction",
        "parent": "gas_stove",
        "gx": 3.3, "gy": -0.45,
        "short": "Индукция",
        "name": "Индукционная панель",
        "desc": "Мгновенный нагрев. Сокращает время жарки на 0.35 сек.",
        "type": "cook_time", "value": 0.35,
        "level": 0, "max_level": 4,
        "cost": 980, "cost_mult": 2.4,
        "color": (80, 150, 235)
    },
    {
        "id": "air_grill",
        "parent": "lid",
        "gx": 3.3, "gy": 0.65,
        "short": "Аэрогриль",
        "name": "Конвекционный обдув",
        "desc": "Увеличивает бонус за идеальную прожарку на +35% за уровень.",
        "type": "perfect_bonus", "value": 0.35,
        "level": 0, "max_level": 4,
        "cost": 2600, "cost_mult": 2.45,
        "color": (120, 200, 220)
    },

    # --- ВЕТКА ВНИЗ: СПЕЦИИ И ПОДАЧА ---
    {
        "id": "spices",
        "parent": "root",
        "gx": 0.0, "gy": 1.2,
        "short": "Специи",
        "name": "Соль и чёрный перец",
        "desc": "Базовый вкус. +12% к итоговой цене порции за уровень.",
        "type": "mult", "value": 0.12,
        "level": 0, "max_level": 8,
        "cost": 45, "cost_mult": 1.95,
        "color": (195, 155, 110)
    },
    {
        "id": "sauces",
        "parent": "spices",
        "gx": -0.85, "gy": 2.2,
        "short": "Соусы",
        "name": "Фирменные соусы",
        "desc": "Песто и сырный соус. +18% к итоговой цене за уровень.",
        "type": "mult", "value": 0.18,
        "level": 0, "max_level": 6,
        "cost": 190, "cost_mult": 2.05,
        "color": (225, 135, 65)
    },
    {
        "id": "plating",
        "parent": "spices",
        "gx": 0.85, "gy": 2.2,
        "short": "Подача",
        "name": "Ресторанная подача",
        "desc": "Красивые тарелки. +45 монет к каждой порции за уровень.",
        "type": "flat", "value": 45,
        "level": 0, "max_level": 6,
        "cost": 320, "cost_mult": 2.05,
        "color": (130, 195, 185)
    },
    {
        "id": "gourmet",
        "parent": "plating",
        "gx": 0.65, "gy": 3.3,
        "short": "Шеф-меню",
        "name": "Авторское меню",
        "desc": "Высокая кухня. +40% к итоговой цене блюда за уровень.",
        "type": "mult", "value": 0.40,
        "level": 0, "max_level": 5,
        "cost": 1350, "cost_mult": 2.35,
        "color": (235, 190, 60)
    },
    {
        "id": "secret_recipe",
        "parent": "sauces",
        "gx": -0.65, "gy": 3.3,
        "short": "Секрет",
        "name": "Тайный рецепт шефа",
        "desc": "Легендарная заправка. +55% к итоговой цене за уровень.",
        "type": "mult", "value": 0.55,
        "level": 0, "max_level": 4,
        "cost": 4800, "cost_mult": 2.45,
        "color": (215, 115, 180)
    },

    # --- ВЕТКА ВЛЕВО: АВТОМАТИЗАЦИЯ ---
    {
        "id": "auto_timer",
        "parent": "root",
        "gx": -1.2, "gy": 0.0,
        "short": "Авто-старт",
        "name": "Кухонный таймер",
        "desc": "Повар сам начинает жарку, но без вашего контроля устаёт!",
        "type": "auto_start", "value": 1,
        "level": 0, "max_level": 1,
        "cost": 150, "cost_mult": 1.0,
        "color": (90, 190, 140)
    },
    {
        "id": "assistant",
        "parent": "auto_timer",
        "gx": -2.2, "gy": -0.75,
        "short": "Помощник",
        "name": "Помощник повара",
        "desc": "Подготавливает продукты. Ускоряет готовку на 8% за уровень.",
        "type": "auto_speed", "value": 0.08,
        "level": 0, "max_level": 6,
        "cost": 380, "cost_mult": 2.15,
        "color": (105, 175, 225)
    },
    {
        "id": "sous_chef",
        "parent": "auto_timer",
        "gx": -2.2, "gy": 0.75,
        "short": "Су-шеф",
        "name": "Опытный су-шеф",
        "desc": "+22% к итоговой цене и замедляет накопление усталости.",
        "type": "mult", "value": 0.22,
        "level": 0, "max_level": 5,
        "cost": 750, "cost_mult": 2.25,
        "color": (155, 135, 220)
    },
    {
        "id": "coffee_machine",
        "parent": "assistant",
        "gx": -3.3, "gy": -0.45,
        "short": "Кофе",
        "name": "Эспрессо-машина",
        "desc": "Повар меньше устаёт на автопилоте и быстрее восстанавливает силы.",
        "type": "stamina", "value": 0.20,
        "level": 0, "max_level": 4,
        "cost": 1900, "cost_mult": 2.35,
        "color": (165, 115, 75)
    },
    {
        "id": "franchise",
        "parent": "sous_chef",
        "gx": -3.3, "gy": 0.65,
        "short": "Сеть кафе",
        "name": "Кулинарная франшиза",
        "desc": "Пассивный доход каждые 3 сек (+40% от цены порции за уровень).",
        "type": "passive", "value": 0.40,
        "level": 0, "max_level": 4,
        "cost": 6200, "cost_mult": 2.5,
        "color": (95, 210, 170)
    },
]

# Концовки игры
ENDINGS = {
    "gourmet": {
        "title": "Маэстро высокой кухни",
        "subtitle": "Концовка гурмана",
        "desc": "Ваша яичница с трюфелем, мраморной говядиной и икрой получила три звезды Мишлен. Столики забронированы на годы вперёд!",
        "color": (245, 200, 70),
    },
    "speed": {
        "title": "Повелитель огня и чугуна",
        "subtitle": "Концовка спидраннера",
        "desc": "Ваша сковорода раскалена до предела! Вы обжариваете порцию с идеальной точностью быстрее, чем моргнёт клиент.",
        "color": (235, 110, 65),
    },
    "auto": {
        "title": "Магнат кулинарной империи",
        "subtitle": "Концовка автоматизации",
        "desc": "Ваша сеть ресторанов и команда су-шефов работают как швейцарские часы, принося миллионы по всему миру!",
        "color": (95, 195, 150),
    },
    "true": {
        "title": "Абсолютный Бог Яичницы",
        "subtitle": "Истинная концовка (100%)",
        "desc": "Вы достигли абсолютного совершенства во всём: идеальный вкус, невероятная скорость и мировая франшиза. Легенда кулинарии!",
        "color": (180, 130, 245),
    },
}
