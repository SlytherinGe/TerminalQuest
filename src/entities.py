"""
Entity definitions for the game.
"""

from dataclasses import dataclass, field
from enum import Enum
from typing import Dict, List, Optional, Tuple

import random


class EntityType(Enum):
    """Entity type identifiers."""
    PLAYER = '@'
    WALL = '#'
    FLOOR = '.'
    STAIRS = '>'
    MONSTER = 'M'
    GOLD = 'G'
    POTION = '+'
    WEAPON = 'W'
    ARMOR = 'A'
    EQUIPMENT = 'E'
    PP_FOUNTAIN = '*'  # PP回复点
    HEALER = 'H'  # 治疗师


class MoveType(Enum):
    """Move type classifications."""
    PHYSICAL = "physical"
    SPECIAL = "special"
    HEALING = "healing"
    BUFF = "buff"
    DEBUFF = "debuff"


@dataclass
class Entity:
    """Represents any entity on the map."""
    x: int
    y: int
    char: str
    name: str
    hp: int = 0
    max_hp: int = 0
    attack: int = 0
    defense: int = 0
    gold: int = 0
    is_visible: bool = False
    level: int = 1
    exp: int = 0
    max_exp: int = 100
    speed: int = 2  # Movement frequency (lower = faster)
    move_counter: int = 0  # Counter for turn-based movement
    moves: List['Move'] = field(default_factory=list)
    equipment: Dict[str, Optional['Equipment']] = field(default_factory=lambda: {'weapon': None, 'armor': None})

    def __post_init__(self) -> None:
        """Initialize mutable defaults."""
        if self.moves is None:
            self.moves = []
        if self.equipment is None:
            self.equipment = {'weapon': None, 'armor': None}


@dataclass
class Move:
    """Represents a combat move/skill."""
    name: str
    move_type: MoveType
    power: int
    accuracy: float = 1.0
    pp: int = 10
    max_pp: int = 10
    description: str = ""

    def use(self, user: Entity, target: Entity) -> str:
        """Execute the move and return battle message."""
        if random.random() > self.accuracy:
            return f"{user.name} 的 {self.name} 没有命中！"

        if self.move_type == MoveType.HEALING:
            return self._execute_healing(user)

        damage = self._calculate_damage(user, target)
        target.hp = max(0, target.hp - damage)
        self.pp -= 1

        if self.move_type == MoveType.DEBUFF:
            target.defense = max(1, target.defense - 1)
            return f"{user.name} 使用了 {self.name}！{target.name} 的防御下降了！造成 {damage} 伤害！"

        return f"{user.name} 使用了 {self.name}！对 {target.name} 造成了 {damage} 伤害！"

    def _execute_healing(self, user: Entity) -> str:
        """Execute healing move."""
        heal = int(self.power * (1 + user.level * 0.05))
        old_hp = user.hp
        user.hp = min(user.max_hp, user.hp + heal)
        self.pp -= 1
        return f"{user.name} 使用了 {self.name}，恢复了 {user.hp - old_hp} HP！"

    def _calculate_damage(self, user: Entity, target: Entity) -> int:
        """Calculate damage value."""
        base_damage = (user.attack * self.power) / 10
        level_bonus = 1 + (user.level - 1) * 0.1
        random_factor = random.uniform(0.9, 1.1)
        defense_reduction = target.defense / (target.defense + 20)

        damage = int(base_damage * level_bonus * random_factor * defense_reduction)
        return max(1, damage)

    def __copy__(self) -> 'Move':
        """Create a copy of this move."""
        return Move(
            name=self.name,
            move_type=self.move_type,
            power=self.power,
            accuracy=self.accuracy,
            pp=self.pp,
            max_pp=self.max_pp,
            description=self.description
        )


@dataclass
class Equipment:
    """Represents equipable items."""
    name: str
    equipment_type: str
    attack_bonus: int = 0
    defense_bonus: int = 0
    hp_bonus: int = 0
    rarity: int = 1

    def get_total_bonus(self) -> Dict[str, int]:
        """Get all stat bonuses."""
        return {
            'attack': self.attack_bonus,
            'defense': self.defense_bonus,
            'max_hp': self.hp_bonus
        }

    @property
    def rarity_name(self) -> str:
        """Get rarity display name."""
        names = {1: "普通", 2: "稀有", 3: "史诗", 4: "传说"}
        return names.get(self.rarity, "普通")


@dataclass
class Room:
    """Represents a dungeon room."""
    x1: int
    y1: int
    x2: int
    y2: int

    @property
    def center(self) -> Tuple[int, int]:
        """Get room center coordinates."""
        return ((self.x1 + self.x2) // 2, (self.y1 + self.y2) // 2)

    @property
    def width(self) -> int:
        """Get room width."""
        return self.x2 - self.x1

    @property
    def height(self) -> int:
        """Get room height."""
        return self.y2 - self.y1
