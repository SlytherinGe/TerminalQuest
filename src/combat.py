"""
Combat system and battle mechanics.
"""

import random
from typing import List, Optional

from src.constants import (
    MAX_LEVEL, EXP_CURVE_BASE, EXP_CURVE_MULTIPLIER,
    HP_BONUS_PER_LEVEL, ATTACK_BONUS_PER_LEVEL, DEFENSE_BONUS_PER_LEVEL,
    MOVE_LEARN_TABLE, POTION_HEAL_AMOUNT, MONSTER_TAUNTS
)
from src.entities import Entity, Equipment
from src.data import MOVE_LIBRARY


class CombatSystem:
    """Handles all combat-related logic."""

    def __init__(self) -> None:
        pass

    def calculate_damage(
        self,
        attacker: Entity,
        defender: Entity,
        base_power: int,
    ) -> int:
        """Calculate damage from attacker to defender."""
        base = (attacker.attack * base_power) / 10
        level_bonus = 1 + (attacker.level - 1) * 0.1
        random_factor = random.uniform(0.9, 1.1)
        defense_reduction = defender.defense / (defender.defense + 20)

        damage = int(base * level_bonus * random_factor * defense_reduction)
        return max(1, damage)

    def add_experience(self, entity: Entity, exp_amount: int) -> str:
        """Add experience and check for level up."""
        if entity.level >= MAX_LEVEL:
            return ""

        entity.exp += exp_amount
        if entity.exp >= entity.max_exp:
            return self._level_up(entity)
        return ""

    def _level_up(self, entity: Entity) -> str:
        """Handle level up."""
        entity.level += 1
        entity.exp = entity.exp - entity.max_exp
        entity.max_exp = int(entity.max_exp * EXP_CURVE_MULTIPLIER)

        entity.max_hp += HP_BONUS_PER_LEVEL
        entity.hp = entity.max_hp
        entity.attack += ATTACK_BONUS_PER_LEVEL
        entity.defense += DEFENSE_BONUS_PER_LEVEL

        msg = f"\n升级了！现在是 {entity.level} 级！攻击力+{ATTACK_BONUS_PER_LEVEL}，防御力+{DEFENSE_BONUS_PER_LEVEL}，最大HP+{HP_BONUS_PER_LEVEL}！"

        new_move = self.learn_new_move(entity)
        if new_move:
            msg += f"\n学会了新招式 {new_move.name}！"

        return msg

    def learn_new_move(self, entity: Entity):
        """Learn new move based on level."""
        if entity.level in MOVE_LEARN_TABLE:
            move_name = MOVE_LEARN_TABLE[entity.level]
            if move_name in MOVE_LIBRARY:
                existing = [m.name for m in entity.moves]
                if move_name not in existing:
                    new_move = MOVE_LIBRARY[move_name].__copy__()
                    entity.moves.append(new_move)
                    return new_move
        return None

    def equip_item(self, player: Entity, equipment: Equipment) -> str:
        """Equip an item and return message."""
        slot = equipment.equipment_type
        old_equip = player.equipment.get(slot)

        if old_equip:
            player.gold += old_equip.rarity * 10

        player.equipment[slot] = equipment

        return (f"装备了 {equipment.name}！{equipment.rarity_name}{slot}，"
                f"攻击力+{equipment.attack_bonus}，防御力+{equipment.defense_bonus}，"
                f"HP+{equipment.hp_bonus}")

    def get_equipment_bonus(self, entity: Entity) -> dict:
        """Calculate total equipment bonuses."""
        bonus = {'attack': 0, 'defense': 0, 'max_hp': 0}
        for equip in entity.equipment.values():
            if equip:
                for key in bonus:
                    bonus[key] += equip.get_total_bonus().get(key, 0)
        return bonus

    def get_total_stats(self, entity: Entity) -> dict:
        """Calculate total stats including equipment and level bonuses."""
        base = {
            'attack': entity.attack,
            'defense': entity.defense,
            'max_hp': entity.max_hp
        }
        equip_bonus = self.get_equipment_bonus(entity)
        level_bonus = entity.level * 2

        return {
            'attack': base['attack'] + equip_bonus['attack'] + level_bonus,
            'defense': base['defense'] + equip_bonus['defense'],
            'max_hp': base['max_hp'] + equip_bonus['max_hp'] + entity.level * 10
        }

    def use_potion(self, player: Entity, total_stats: dict = None) -> str:
        """Use a potion and return message."""
        if total_stats is None:
            total_stats = self.get_total_stats(player)
        old_hp = player.hp
        max_hp = total_stats['max_hp']
        player.hp = min(max_hp, player.hp + POTION_HEAL_AMOUNT)
        healed = player.hp - old_hp
        return f"使用药水恢复了 {healed} HP！"

    def monster_attack(self, monster: Entity, player: Entity, total_stats: dict = None) -> tuple[int, bool]:
        """Monster attacks player, returns damage and if player died."""
        if total_stats is None:
            total_stats = self.get_total_stats(player)
        defense = total_stats['defense']
        damage = max(1, monster.attack - defense + random.randint(-2, 2))
        player.hp -= damage
        return damage, player.hp <= 0

    def get_taunt(self, monster: Entity, taunt_type: str) -> Optional[str]:
        """Get a random taunt message for a monster."""
        taunts = MONSTER_TAUNTS.get(monster.name, {})
        if taunt_type in taunts:
            taunt = taunts[taunt_type]
            # If it's a list, choose randomly
            if isinstance(taunt, list) and taunt:
                return random.choice(taunt)
            # If it's a string, return as is
            return taunt
        return None

    def get_random_taunt(self, monster: Entity, taunt_types: List[str]) -> Optional[str]:
        """Get a random taunt from the given types."""
        taunts = MONSTER_TAUNTS.get(monster.name, {})
        available = []
        for t in taunt_types:
            if t in taunts:
                taunt = taunts[t]
                # If it's a list, extend with all items
                if isinstance(taunt, list):
                    available.extend(taunt)
                else:
                    available.append(taunt)
        if available:
            return random.choice(available)
        return None


class RandomEvent:
    """Represents a random event in battle."""

    # Event types
    COUNTER = "counter"      # Press key for extra damage
    DODGE = "dodge"          # Press key to dodge
    CRITICAL = "critical"    # This attack will be critical
    WEAKEN = "weaken"        # Monster can't attack this turn
    HEAL = "heal"            # Restore some HP
    GLITCH = "glitch"        # Screen glitch effect

    def __init__(
        self,
        event_type: str,
        name: str,
        description: str,
        prompt: str,
        success_key: str = "",
        chance: float = 0.15,
    ):
        self.event_type = event_type
        self.name = name
        self.description = description
        self.prompt = prompt
        self.success_key = success_key
        self.chance = chance

    def trigger(self, player_input: str) -> bool:
        """Process the event based on player input."""
        if self.event_type in (self.COUNTER, self.DODGE):
            return player_input.lower() == self.success_key.lower()
        return True  # Auto-success for passive events


# Define available random events
RANDOM_EVENTS = [
    RandomEvent(
        RandomEvent.COUNTER,
        "反击时刻",
        "按键触发额外伤害！",
        "按 J 键反击！",
        "j",
        0.15,
    ),
    RandomEvent(
        RandomEvent.DODGE,
        "闪避时刻",
        "按键触发闪避！",
        "按 K 键闪避！",
        "k",
        0.12,
    ),
    RandomEvent(
        RandomEvent.CRITICAL,
        "暴击时刻",
        "这次攻击必定暴击！",
        "好运来！",
        "",
        0.18,
    ),
    RandomEvent(
        RandomEvent.WEAKEN,
        "虚弱时刻",
        "怪物这回合无法攻击！",
        "怪物变得虚弱了！",
        "",
        0.10,
    ),
    RandomEvent(
        RandomEvent.HEAL,
        "治疗时刻",
        "恢复一定HP！",
        "HP恢复了！",
        "",
        0.12,
    ),
    RandomEvent(
        RandomEvent.GLITCH,
        "干扰时刻",
        "屏幕受到干扰！",
        "干扰！干扰！",
        "",
        0.08,
    ),
]


class BattleEngine:
    """Handles the battle interface and flow."""

    def __init__(self, combat: CombatSystem) -> None:
        self.combat = combat
        self.current_event: Optional[RandomEvent] = None

    def check_random_event(self) -> Optional[RandomEvent]:
        """Check if a random event triggers. Returns event or None."""
        for event in RANDOM_EVENTS:
            if random.random() < event.chance:
                self.current_event = event
                return event
        return None

    def apply_event_effect(
        self,
        event: RandomEvent,
        player: Entity,
        monster: Entity,
        player_input: str,
        messages: List[str],
    ) -> None:
        """Apply the effect of a random event."""
        if event.event_type == RandomEvent.COUNTER:
            if event.trigger(player_input):
                extra_damage = int(monster.max_hp * 0.15)
                monster.hp = max(0, monster.hp - extra_damage)
                messages.append(f"反击成功！额外造成 {extra_damage} 伤害！")

        elif event.event_type == RandomEvent.DODGE:
            # Will be handled in monster attack phase
            messages.append(f"进入闪避模式！")

        elif event.event_type == RandomEvent.CRITICAL:
            # This is handled by modifying damage in use()
            messages.append(f"暴击时刻！伤害翻倍！")

        elif event.event_type == RandomEvent.WEAKEN:
            messages.append(f"怪物变得虚弱了！无法攻击！")

        elif event.event_type == RandomEvent.HEAL:
            heal = int(player.max_hp * 0.2)
            player.hp = min(player.max_hp, player.hp + heal)
            messages.append(f"HP恢复了 {heal} 点！")

        elif event.event_type == RandomEvent.GLITCH:
            messages.append(f"屏幕受到干扰！")

    def process_turn(
        self,
        player: Entity,
        monster: Entity,
        selected_move_index: int,
        messages: List[str],
        dodge_active: bool = False,
    ) -> bool:
        """Process one battle turn, returns True if monster defeated."""
        if selected_move_index >= len(player.moves):
            return False

        move = player.moves[selected_move_index]

        if move.pp <= 0:
            messages.append(f"{move.name} 的 PP 不足！")
            return False

        # Check for critical event (modify power temporarily)
        if self.current_event and self.current_event.event_type == RandomEvent.CRITICAL:
            original_power = move.power
            move.power = int(move.power * 2)
            msg = move.use(player, monster)
            move.power = original_power  # Restore
        else:
            msg = move.use(player, monster)

        messages.append(msg)

        if monster.hp <= 0:
            self.current_event = None
            return True

        # Check for weaken event - monster can't attack
        if self.current_event and self.current_event.event_type == RandomEvent.WEAKEN:
            messages.append(f"{monster.name} 无法攻击！")
            self.current_event = None
            return False

        # Monster counterattack (check for dodge)
        if dodge_active:
            messages.append(f"闪避成功！躲过了攻击！")
        elif monster.moves:
            monster_move = random.choice(monster.moves)
            msg = monster_move.use(monster, player)
            messages.append(msg)

        self.current_event = None
        return False
