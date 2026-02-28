"""
Game data libraries - predefined moves and equipment.
"""

from src.entities import Move, Equipment, MoveType

# Predefined move library
MOVE_LIBRARY: dict[str, Move] = {
    # Basic attack moves
    "撞击": Move("撞击", MoveType.PHYSICAL, power=30, accuracy=1.0, pp=30, max_pp=30, description="最基本的攻击"),
    "抓": Move("抓", MoveType.PHYSICAL, power=35, accuracy=0.95, pp=25, max_pp=25, description="用爪子攻击"),
    "舌舔": Move("舌舔", MoveType.PHYSICAL, power=40, accuracy=0.90, pp=20, max_pp=20, description="用舌头攻击"),

    # Physical moves
    "猛击": Move("猛击", MoveType.PHYSICAL, power=50, accuracy=0.85, pp=15, max_pp=15, description="强力物理攻击"),
    "碎岩": Move("碎岩", MoveType.PHYSICAL, power=45, accuracy=0.90, pp=15, max_pp=15, description="粉碎岩石的攻击"),
    "十字斩": Move("十字斩", MoveType.PHYSICAL, power=55, accuracy=0.80, pp=10, max_pp=10, description="交叉斩击"),

    # Special moves
    "火花": Move("火花", MoveType.SPECIAL, power=45, accuracy=0.95, pp=20, max_pp=20, description="发射火焰"),
    "水枪": Move("水枪", MoveType.SPECIAL, power=40, accuracy=0.95, pp=20, max_pp=20, description="发射水柱"),
    "电击": Move("电击", MoveType.SPECIAL, power=45, accuracy=0.95, pp=20, max_pp=20, description="释放电流"),
    "毒粉": Move("毒粉", MoveType.SPECIAL, power=30, accuracy=0.85, pp=25, max_pp=25, description="撒出毒粉"),

    # Healing and support moves
    "治愈": Move("治愈", MoveType.HEALING, power=30, pp=20, max_pp=20, description="恢复自身HP"),
    "光之壁": Move("光之壁", MoveType.BUFF, power=0, pp=15, max_pp=15, description="提升防御"),
    "诅咒": Move("诅咒", MoveType.DEBUFF, power=20, accuracy=0.80, pp=15, max_pp=15, description="造成伤害并降低防御"),
}

# Predefined equipment library
EQUIPMENT_LIBRARY: dict[str, Equipment] = {
    # Weapons
    "木剑": Equipment("木剑", "weapon", attack_bonus=3, rarity=1),
    "铁剑": Equipment("铁剑", "weapon", attack_bonus=8, rarity=2),
    "钢剑": Equipment("钢剑", "weapon", attack_bonus=15, rarity=3),
    "圣剑": Equipment("圣剑", "weapon", attack_bonus=25, rarity=4),

    # Shields
    "木盾": Equipment("木盾", "armor", defense_bonus=3, rarity=1),
    "铁盾": Equipment("铁盾", "armor", defense_bonus=8, rarity=2),
    "钢盾": Equipment("钢盾", "armor", defense_bonus=15, rarity=3),
    "圣盾": Equipment("圣盾", "armor", defense_bonus=25, rarity=4),

    # Armor
    "皮甲": Equipment("皮甲", "armor", defense_bonus=2, hp_bonus=20, rarity=1),
    "锁甲": Equipment("锁甲", "armor", defense_bonus=5, hp_bonus=40, rarity=2),
    "板甲": Equipment("板甲", "armor", defense_bonus=10, hp_bonus=80, rarity=3),
    "圣甲": Equipment("圣甲", "armor", defense_bonus=18, hp_bonus=150, rarity=4),
}

# Initial player moves
INITIAL_MOVES: list[Move] = [
    MOVE_LIBRARY["撞击"].__copy__(),
    MOVE_LIBRARY["治愈"].__copy__(),
]
