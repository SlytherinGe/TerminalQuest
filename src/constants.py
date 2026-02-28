"""
Game constants and configuration.
"""

# Map dimensions
WIDTH = 80
HEIGHT = 24

# Room generation
MIN_ROOM_SIZE = 4
MAX_ROOM_SIZE = 10
MAX_ROOMS = 10
VIEW_RADIUS = 6

# Player settings
PLAYER_START_HP = 100
PLAYER_START_ATTACK = 10
PLAYER_START_DEFENSE = 2
MAX_LEVEL = 50
EXP_CURVE_BASE = 100

# Combat settings
POTION_HEAL_AMOUNT = 30

# Monster spawn rate
MONSTER_SPAWN_CHANCE = 0.7
ITEM_SPAWN_CHANCE = 0.5

# Level scaling
HP_PER_LEVEL = 5
ATTACK_PER_LEVEL = 1
HP_BONUS_PER_LEVEL = 10
ATTACK_BONUS_PER_LEVEL = 3
DEFENSE_BONUS_PER_LEVEL = 1
EXP_CURVE_MULTIPLIER = 1.5

# Equipment rarity weights by dungeon level
RARITY_WEIGHTS = {
    (1, 2): [(1, 70), (2, 25), (3, 5), (4, 0)],
    (3, 5): [(1, 50), (2, 35), (3, 13), (4, 2)],
    (6, 10): [(1, 30), (2, 40), (3, 25), (4, 5)],
    (11, float('inf')): [(1, 20), (2, 35), (3, 30), (4, 15)],
}

# Monster definitions: (name, base_hp, base_attack, base_defense, gold, level, exp, moves, speed)
# Speed: how many player moves before monster moves (lower = faster)
MONSTER_TEMPLATES = [
    ("Slime", 20, 3, 1, 5, 1, 20, ["撞击", "毒粉"], 3),
    ("Goblin", 30, 5, 2, 10, 2, 35, ["抓", "撞击"], 1),
    ("Skeleton", 40, 7, 2, 15, 3, 50, ["抓", "碎岩"], 2),
    ("Orc", 50, 10, 3, 20, 4, 80, ["猛击", "撞击"], 3),
]

# Monster taunts for battle dialogue (lists for random selection)
MONSTER_TAUNTS = {
    "Slime": {
        "intro": [
            "我是一坨勇敢的史莱姆！",
            "咕叽咕叽！",
            "别小看史莱姆！",
            "俺是这一片的霸主！",
        ],
        "attack": [
            "尝尝我的粘液攻击！",
            "看我的弹跳！",
            "粘你一身！",
            "嘿呀！",
        ],
        "hurt": [
            "哎呀！好痛！",
            "咕哇！",
            "好疼好疼！",
            "你要赔偿我的粘液！",
        ],
        "defeat": [
            "我还会再回来的...",
            "咕叽...（倒地）",
            "这不可能...",
            "胜败乃兵家常事...",
        ],
        "idle": [
            "dui dui~",
            "咕叽~",
            "波姿波姿~",
        ],
    },
    "Goblin": {
        "intro": [
            "我是灵活的哥布林！",
            "嘿嘿！发现猎物！",
            "此树是我栽！",
            "打劫！",
        ],
        "attack": [
            "看我的喵喵拳！",
            "吃我一刀！",
            "嘿哈！",
            "接招！",
        ],
        "hurt": [
            "啊！你弄疼我了！",
            "嗷呜！",
            "好痛！",
            "我会让你后悔的！",
        ],
        "defeat": [
            "大哥会帮我报仇的...",
            "我不甘心...",
            "胜...胜之不武...",
            "别得意太早！",
        ],
        "idle": [
            "嘿嘿~",
            "摩擦摩擦~",
            "嘿嘿嘿~",
        ],
    },
    "Skeleton": {
        "intro": [
            "我是一具没有感情的骷髅！",
            "又一个送死的...",
            "咔咔...冒险者...",
            "来陪我吧...",
        ],
        "attack": [
            "尝尝骨头套餐！",
            "断骨打击！",
            "咔咔！",
            "接招！",
        ],
        "hurt": [
            "我的骨头要散了！",
            "咔...好痛...",
            "你...惹怒我了...",
            "这...不可能...",
        ],
        "defeat": [
            "resurrection... someday...",
            "我...还会...回来...",
            "咔...咔...",
            "死亡...不是终点...",
        ],
        "idle": [
            "咔咔~",
            "咯吱咯吱~",
            "咔...咔...",
        ],
    },
    "Orc": {
        "intro": [
            "俺是强大的兽人！",
            "又一个来找死的！",
            "受死吧！",
            "滚出我的领地！",
        ],
        "attack": [
            "吃俺一斧！",
            "哈！",
            "去死吧！",
            "斧下留人！",
        ],
        "hurt": [
            "嗷！卑鄙的冒险者！",
            "嗷呜！",
            "你...惹怒俺了！",
            "好痛！但是俺不会倒下！",
        ],
        "defeat": [
            "俺...还会...回来...",
            "俺不甘心...",
            "部落会替俺报仇...",
            "不要...得意...",
        ],
        "idle": [
            "grrr...",
            "哼！",
            "嗯嗯~",
        ],
    },
}

# Monster ASCII art for battle screen
MONSTER_ART = {
    "Slime": [
        "  ___  ",
        " / o \\ ",
        "|  _  |",
        " \\___/ ",
    ],
    "Goblin": [
        "  /\\  ",
        " /  \\ ",
        " |--| ",
        " /  \\ ",
    ],
    "Skeleton": [
        "  __  ",
        " /  \\ ",
        "|o  o|",
        "| __ |",
    ],
    "Orc": [
        "  ____ ",
        " / _ \\ ",
        "( / \\ )",
        " \\_-_/ ",
    ],
}

# Move learn table by level
MOVE_LEARN_TABLE = {
    2: "抓",
    3: "火花",
    4: "水枪",
    5: "电击",
    7: "猛击",
    9: "碎岩",
    11: "十字斩",
    14: "光之壁",
    17: "诅咒",
}
