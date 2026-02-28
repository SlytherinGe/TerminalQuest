"""
Main game engine.
"""

import random
from typing import Optional, List, Set

import curses

from src.constants import (
    WIDTH, HEIGHT,
    PLAYER_START_HP, PLAYER_START_ATTACK, PLAYER_START_DEFENSE,
    VIEW_RADIUS, MONSTER_SPAWN_CHANCE
)
from src.entities import Entity, Equipment, EntityType
from src.map import MapGenerator, FieldOfView
from src.combat import CombatSystem, BattleEngine
from src.renderer import Renderer
from src.data import INITIAL_MOVES
from src.story import (
    FLOOR_THEMES, LORE_ENTRIES, MEMORY_FRAGMENTS,
    FLASHBACKS, get_floor_lore, get_memory_fragment, get_boss_dialogue,
    MemoryFragment
)


class Game:
    """Main game engine coordinating all systems."""

    def __init__(self, stdscr: curses.window) -> None:
        self.stdscr = stdscr
        self.dungeon_level = 1
        self.score = 0
        self.turn = 0
        self.game_over = False
        self.message = ""

        # Story state
        self.understanding_points: int = 0
        self.memory_fragments: List[MemoryFragment] = []
        self.flashbacks_seen: Set[str] = set()
        self.lore_discovered: Set[str] = set()
        self.current_floor_intro_shown: bool = False
        self.ending_chosen: Optional[str] = None

        self.map_width = WIDTH
        self.map_height = HEIGHT - 4

        self.renderer = Renderer(stdscr)
        self.combat = CombatSystem()
        self.battle_engine = BattleEngine(self.combat)

        self.map_gen: Optional[MapGenerator] = None
        self.fov: Optional[FieldOfView] = None
        self.player: Optional[Entity] = None

    def run(self) -> None:
        """Main game loop."""
        self._init_dungeon()

        while not self.game_over:
            self._render()
            self._handle_input()

        self._game_over_screen()

    def _init_dungeon(self) -> None:
        """Initialize a new dungeon level."""
        self.map_gen = MapGenerator(
            self.map_width,
            self.map_height,
            self.dungeon_level,
        )
        self.map_gen.generate()
        self.map_gen.add_stairs()
        self.map_gen.add_pp_fountains()

        self.fov = FieldOfView(
            self.map_gen.map_data,
            self.map_width,
            self.map_height,
        )

        if self.player is None:
            self.player = self._create_player()
        else:
            start_pos = self.map_gen.get_start_position()
            self.player.x = start_pos[0]
            self.player.y = start_pos[1]

        self._update_fov()

        # Show floor intro story
        self._show_floor_intro()

    def _show_floor_intro(self) -> None:
        """Show story intro for the current floor."""
        floor = self.dungeon_level
        if floor > 6:
            return

        theme = FLOOR_THEMES.get(floor, {})
        if not theme:
            return

        # Get entrance lore
        lore_key = f"floor_{floor}_entrance"
        lore_text = get_floor_lore(floor, lore_key)

        # If no specific lore, use theme intro
        if not lore_text:
            lore_text = f"【{theme['name']}】\n{theme['intro']}"

        self._show_story_screen(lore_text)

    def _show_story_screen(self, text: str) -> None:
        """Display a story/lore screen and wait for input."""
        self.stdscr.clear()

        # Title
        self.stdscr.attron(curses.color_pair(1) | curses.A_REVERSE)
        self.stdscr.addstr(0, 0, " === 记忆片段 === ".center(WIDTH - 1))
        self.stdscr.attroff(curses.color_pair(1) | curses.A_REVERSE)

        # Text with word wrap
        lines = self._wrap_text(text, WIDTH - 4)
        for i, line in enumerate(lines):
            if i + 2 < HEIGHT - 3:
                self.stdscr.addstr(i + 2, 2, line)

        # Continue prompt
        prompt_y = HEIGHT - 3
        self.stdscr.addstr(prompt_y, 0, " 按Enter键继续... ".center(WIDTH), curses.color_pair(1) | curses.A_REVERSE)

        self.stdscr.refresh()

        # Wait for Enter key only (not any key) to prevent accidental skip during movement
        while True:
            key = self.stdscr.getch()
            if key in (curses.KEY_ENTER, ord('\n'), ord(' ')):
                break

    def _wrap_text(self, text: str, width: int) -> List[str]:
        """Wrap text to fit within width."""
        lines = []
        for paragraph in text.split('\n'):
            words = paragraph.split()
            if not words:
                lines.append("")
                continue
            current = ""
            for word in words:
                if len(current) + len(word) + 1 <= width:
                    current = current + (" " if current else "") + word
                else:
                    if current:
                        lines.append(current)
                    current = word
            if current:
                lines.append(current)
        return lines

    def _create_player(self) -> Entity:
        """Create a new player entity."""
        start_pos = self.map_gen.get_start_position()
        return Entity(
            x=start_pos[0],
            y=start_pos[1],
            char=EntityType.PLAYER.value,
            name="玩家",
            hp=PLAYER_START_HP,
            max_hp=PLAYER_START_HP,
            attack=PLAYER_START_ATTACK,
            defense=PLAYER_START_DEFENSE,
            gold=0,
            level=1,
            exp=0,
            max_exp=100,
            moves=INITIAL_MOVES,
        )

    def _update_fov(self) -> None:
        """Update field of view."""
        if self.player and self.fov:
            visible, explored = self.fov.compute(
                self.player.x,
                self.player.y,
                VIEW_RADIUS,
            )
            self.map_gen.visible = visible
            self.map_gen.explored = explored

    def _render(self) -> None:
        """Render the game."""
        # Use werase instead of clear to reduce flickering
        self.stdscr.erase()

        equip_bonus = self.combat.get_equipment_bonus(self.player)
        total_stats = self.combat.get_total_stats(self.player)

        self.renderer.draw_map(
            self.map_gen.map_data,
            self.map_gen.visible,
            self.map_gen.explored,
            self.map_gen.entities,
            self.player,
            self.map_width,
            self.map_height,
        )

        self.renderer.draw_ui(
            self.player,
            self.dungeon_level,
            self.score,
            self.message,
            total_stats,
            equip_bonus,
        )

        self.stdscr.refresh()

    def _handle_input(self) -> None:
        """Handle player input."""
        key = self.stdscr.getch()

        if key in (ord('q'), ord('Q')):
            self.game_over = True
            return
        elif key in (curses.KEY_UP, ord('w'), ord('W')):
            self._move_player(0, -1)
        elif key in (curses.KEY_DOWN, ord('s'), ord('S')):
            self._move_player(0, 1)
        elif key in (curses.KEY_LEFT, ord('a'), ord('A')):
            self._move_player(-1, 0)
        elif key in (curses.KEY_RIGHT, ord('d'), ord('D')):
            self._move_player(1, 0)
        elif key in (ord('f'), ord('F')):
            self._use_potion()

    def _move_player(self, dx: int, dy: int) -> None:
        """Move player in direction."""
        new_x = self.player.x + dx
        new_y = self.player.y + dy

        # Boundary check
        if not (0 <= new_x < self.map_width and 0 <= new_y < self.map_height):
            self.message = "撞到墙了"
            return

        # Wall check
        if self.map_gen.map_data[new_y][new_x] == EntityType.WALL.value:
            self.message = "撞到墙了"
            return

        # Monster check - start battle
        for monster in self.map_gen.monsters:
            if monster.x == new_x and monster.y == new_y:
                self._start_battle(monster)
                return

        # Move
        self.player.x = new_x
        self.player.y = new_y

        # Check items
        self._check_items()

        # Check healer
        self._check_healer(new_x, new_y)

        # Check stairs
        if self.map_gen.map_data[new_y][new_x] == EntityType.STAIRS.value:
            self._descend_stairs()
            return

        # Check PP fountain - show memory fragments here
        if self.map_gen.map_data[new_y][new_x] == EntityType.PP_FOUNTAIN.value:
            self._use_pp_fountain(new_x, new_y)
            self._show_memory_fragments()
            return

        # Check for lore discovery and flashbacks
        self._check_lore_discovery(new_x, new_y)
        self._trigger_flashback()

        # Update FOV
        self._update_fov()

        # Monster turn
        self._monster_turn()

        self.turn += 1

    def _check_items(self) -> None:
        """Pick up items at player position."""
        for item in self.map_gen.items[:]:
            if item.x == self.player.x and item.y == self.player.y:
                if item.char == EntityType.GOLD.value:
                    self.player.gold += item.gold
                    self.score += item.gold
                    self.message = f"捡到 {item.gold} 金币！"
                elif item.char == EntityType.POTION.value:
                    total_stats = self.combat.get_total_stats(self.player)
                    old_hp = self.player.hp
                    self.player.hp = min(total_stats['max_hp'], self.player.hp + item.hp)
                    healed = self.player.hp - old_hp
                    self.message = f"喝下药水恢复了 {healed} HP！"
                elif item.char == EntityType.EQUIPMENT.value and item.equipment:
                    msg = self.combat.equip_item(self.player, item.equipment)
                    self.message = f"发现 {item.name}！{msg}"

                self.map_gen.items.remove(item)
                self.map_gen.entities.remove(item)

    def _check_healer(self, x: int, y: int) -> None:
        """Check if player is at healer position and show healing menu."""
        for entity in self.map_gen.entities:
            if entity.x == x and entity.y == y and entity.char == EntityType.HEALER.value:
                self._show_healing_menu()
                return

    def _show_healing_menu(self) -> None:
        """Show healing purchase menu."""
        total_stats = self.combat.get_total_stats(self.player)
        max_hp = total_stats['max_hp']
        current_hp = self.player.hp
        missing_hp = max_hp - current_hp

        if missing_hp <= 0:
            self.message = "你的HP已经满 了！"
            return

        # Calculate healing cost: 1 gold per 2 HP
        heal_amount = min(missing_hp, 50)  # Max heal 50 HP at a time
        cost = heal_amount // 2

        if cost < 1:
            cost = 1
            heal_amount = 2

        while True:
            self.stdscr.clear()

            # Draw menu
            self.stdscr.attron(curses.color_pair(2) | curses.A_BOLD)
            self.stdscr.addstr(2, WIDTH // 2 - 10, " === 治疗师 === ")
            self.stdscr.attroff(curses.color_pair(2) | curses.A_BOLD)

            self.stdscr.addstr(5, WIDTH // 2 - 15, f"当前HP: {current_hp}/{max_hp}")
            self.stdscr.addstr(7, WIDTH // 2 - 15, f"缺少HP: {missing_hp}")
            self.stdscr.addstr(9, WIDTH // 2 - 15, f"恢复 {heal_amount} HP 需要 {cost} 金币")
            self.stdscr.addstr(11, WIDTH // 2 - 15, f"你拥有: {self.player.gold} 金币")

            self.stdscr.addstr(14, WIDTH // 2 - 12, "[1] 恢复HP")
            self.stdscr.addstr(16, WIDTH // 2 - 12, "[2] 离开")

            if self.player.gold >= cost:
                self.stdscr.addstr(19, WIDTH // 2 - 15, "请选择: ", curses.A_BOLD)
            else:
                self.stdscr.addstr(19, WIDTH // 2 - 18, "金币不足，请选择2离开 ", curses.color_pair(3))

            self.stdscr.refresh()

            key = self.stdscr.getch()

            if key == ord('1') and self.player.gold >= cost:
                # Purchase healing
                self.player.gold -= cost
                self.player.hp = min(max_hp, current_hp + heal_amount)
                self.message = f"治疗师为你恢复了 {heal_amount} HP！"
                return
            elif key == ord('2'):
                self.message = "你离开了治疗师。"
                return

    def _start_battle(self, monster: Entity) -> None:
        """Start battle interface."""
        battle_messages = []
        selected_move_index = 0

        # Show intro taunt
        intro_taunt = self.combat.get_taunt(monster, "intro")
        if intro_taunt:
            battle_messages.append(f"{monster.name}: \"{intro_taunt}\"")

        while True:
            self.stdscr.clear()
            player_stats = self.combat.get_total_stats(self.player)

            self.renderer.draw_battle_screen(
                monster,
                self.player,
                player_stats,
                selected_move_index,
                battle_messages,
            )

            if not monster or monster.hp <= 0:
                break

            if self.player.hp <= 0:
                self.game_over = True
                break

            key = self.stdscr.getch()

            if key in (ord('q'), ord('Q')):
                battle_messages = ["逃跑成功！"]
                break
            elif key in (curses.KEY_UP, ord('w'), ord('W')):
                selected_move_index = max(0, selected_move_index - 1)
            elif key in (curses.KEY_DOWN, ord('s'), ord('S')):
                selected_move_index = min(len(self.player.moves) - 1, selected_move_index + 1)
            elif key in (curses.KEY_ENTER, ord('\n'), ord(' ')):
                # Check for random event BEFORE processing turn
                random_event = self.battle_engine.check_random_event()
                dodge_active = False

                # Handle event if triggered
                if random_event:
                    # Show event message
                    event_msg = f"【{random_event.name}】{random_event.description}"
                    battle_messages.append(event_msg)

                    # Show event prompt and wait for input if needed
                    if random_event.event_type in ("counter", "dodge"):
                        # Draw screen with event message
                        self.stdscr.clear()
                        self.renderer.draw_battle_screen(
                            monster,
                            self.player,
                            player_stats,
                            selected_move_index,
                            battle_messages,
                        )
                        # Show prompt
                        prompt_y = HEIGHT // 2
                        self.stdscr.addstr(prompt_y, WIDTH // 2 - 10, random_event.prompt, curses.color_pair(4) | curses.A_BOLD)
                        self.stdscr.refresh()

                        # Wait for player input
                        event_key = self.stdscr.getch()
                        event_key_char = chr(event_key) if event_key < 256 else ""

                        # Apply event effect
                        self.battle_engine.apply_event_effect(
                            random_event, self.player, monster, event_key_char, battle_messages
                        )

                        if random_event.event_type == "dodge":
                            dodge_active = event_key_char.lower() == random_event.success_key.lower()
                    else:
                        # Auto-apply passive events
                        self.battle_engine.apply_event_effect(
                            random_event, self.player, monster, "", battle_messages
                        )

                # Process the battle turn
                defeated = self.battle_engine.process_turn(
                    self.player,
                    monster,
                    selected_move_index,
                    battle_messages,
                    dodge_active,
                )

                # Add random taunt after player attacks
                if not defeated:
                    hurt_taunt = self.combat.get_random_taunt(monster, ["hurt", "idle"])
                    if hurt_taunt and random.random() > 0.5:
                        battle_messages.append(f"{monster.name}: \"{hurt_taunt}\"")

                if defeated:
                    # Show defeat taunt
                    defeat_taunt = self.combat.get_taunt(monster, "defeat")
                    if defeat_taunt:
                        battle_messages.append(f"{monster.name}: \"{defeat_taunt}\"")

                    gold_reward = monster.gold
                    exp_reward = monster.exp
                    self.player.gold += gold_reward
                    self.score += gold_reward * 2
                    exp_msg = self.combat.add_experience(self.player, exp_reward)
                    battle_messages.append(
                        f"击败 {monster.name}！获得 {gold_reward} 金币，{exp_reward} 经验值！{exp_msg}"
                    )

                    # Check if this was a boss (every monster is special in story mode)
                    # Show boss dialogue and memory fragment
                    if self.dungeon_level <= 6:
                        boss_dialogue = get_boss_dialogue(self.dungeon_level, "defeat")
                        if boss_dialogue:
                            battle_messages.append(f"【{boss_dialogue}】")

                        # Get and show memory fragment
                        fragment = get_memory_fragment(self.dungeon_level)
                        if fragment and fragment not in self.memory_fragments:
                            self.memory_fragments.append(fragment)

                    # Remove monster
                    if monster in self.map_gen.monsters:
                        self.map_gen.monsters.remove(monster)
                    if monster in self.map_gen.entities:
                        self.map_gen.entities.remove(monster)

                    # Handle ending on floor 6
                    if self.dungeon_level == 6:
                        self._handle_ending()
                        return

                    break

                # Limit messages
                if len(battle_messages) > 6:
                    battle_messages = battle_messages[-6:]

            if len(battle_messages) > 8:
                battle_messages = battle_messages[-8:]

        # Redraw battle screen with monster defeated (HP cleared) before waiting for input
        self.stdscr.erase()

        # Save original monster HP and set to 0 for display
        original_hp = monster.hp if monster else 0
        if monster:
            monster.hp = 0
            monster.max_hp = 0

        player_stats = self.combat.get_total_stats(self.player)
        self.renderer.draw_battle_screen(
            monster,
            self.player,
            player_stats,
            0,
            battle_messages[-4:] if battle_messages else [],
        )

        # Restore monster HP (not really needed but for correctness)
        if monster:
            monster.hp = original_hp

        # Clear monster area (top part of screen)
        for y in range(1, 5):
            self.stdscr.addstr(y, 0, " " * (WIDTH - 1))

        # Show "Press any key" message
        self.stdscr.addstr(HEIGHT - 1, 0, " 按Enter键继续... ".center(WIDTH), curses.color_pair(1) | curses.A_REVERSE)
        self.stdscr.refresh()

        # Wait for Enter key only
        while True:
            key = self.stdscr.getch()
            if key in (curses.KEY_ENTER, ord('\n'), ord(' ')):
                break

    def _use_potion(self) -> None:
        """Use a potion."""
        total_stats = self.combat.get_total_stats(self.player)
        self.message = self.combat.use_potion(self.player, total_stats)
        self._monster_turn()
        self.turn += 1

    def _descend_stairs(self) -> None:
        """Descend to next dungeon level."""
        if self.dungeon_level >= 6:
            # Game ends at floor 6
            self._handle_ending()
            return
        self.dungeon_level += 1
        self.message = f"进入地牢第 {self.dungeon_level} 层..."
        self._init_dungeon()

    def _use_pp_fountain(self, x: int, y: int) -> None:
        """Use PP fountain to restore all move PP."""
        # Restore PP for all moves
        total_pp_restored = 0
        for move in self.player.moves:
            restored = move.max_pp - move.pp
            move.pp = move.max_pp
            total_pp_restored += restored

        if total_pp_restored > 0:
            self.message = f"PP喷泉恢复了所有PP！(+{total_pp_restored})"
            # Remove the fountain after use
            self.map_gen.map_data[y][x] = EntityType.FLOOR.value

    def _show_memory_fragments(self) -> None:
        """Show collected memory fragments at PP fountain."""
        if not self.memory_fragments:
            return

        # Build the text
        text = "【记忆碎片】\n\n"

        for fragment in self.memory_fragments:
            text += f"--- {fragment.title} ---\n"
            text += fragment.content + "\n\n"

        text += f"已收集: {len(self.memory_fragments)}/5"

        self._show_story_screen(text)

    def _monster_turn(self) -> None:
        """Process monster AI based on speed."""
        for monster in self.map_gen.monsters[:]:
            # Increment move counter
            monster.move_counter += 1

            # Only move if counter reaches speed threshold
            if monster.move_counter < monster.speed:
                continue

            # Reset counter
            monster.move_counter = 0

            dx, dy = 0, 0

            dist = abs(monster.x - self.player.x) + abs(monster.y - self.player.y)
            if dist <= VIEW_RADIUS:
                # Determine behavior based on distance
                if dist <= 1:
                    # Adjacent to player - don't attack, wait for player to initiate battle
                    continue

                # Chase player
                if monster.x < self.player.x:
                    dx = 1
                elif monster.x > self.player.x:
                    dx = -1
                if monster.y < self.player.y:
                    dy = 1
                elif monster.y > self.player.y:
                    dy = -1

                # Random movement direction (more erratic for variety)
                if random.random() > 0.5 and dx != 0:
                    dy = 0
                else:
                    dx = 0

            # Try to move
            new_x = monster.x + dx
            new_y = monster.y + dy

            # Check if hitting player - stop next to player instead of attacking
            if new_x == self.player.x and new_y == self.player.y:
                # Don't move into player's position, wait for player to initiate battle
                pass
            elif (0 <= new_x < self.map_width and
                  0 <= new_y < self.map_height and
                  self.map_gen.map_data[new_y][new_x] != EntityType.WALL.value and
                  not any(e.x == new_x and e.y == new_y for e in self.map_gen.entities)):
                monster.x = new_x
                monster.y = new_y

    def _handle_ending(self) -> None:
        """Handle the final ending choice."""
        ending_text = """【最终抉择】

织梦者的意识向你伸出手。

"你记得了吗？我们曾经是最好的朋友。
也是最坏的敌人。"

"现在...你要如何选择？"

[1] 与他和解 - 融为一体，继续守护宇宙
[2] 独立离去 - 保持自我，带着记忆离开
[3] 终结一切 - 打破循环，让所有消逝

请选择: """

        self._show_story_screen(ending_text)

        # Wait for choice
        choice_made = False
        while not choice_made:
            self.stdscr.clear()

            # Draw background
            for y in range(HEIGHT):
                self.stdscr.addstr(y, 0, " " * WIDTH, curses.color_pair(1))

            # Title
            self.stdscr.attron(curses.color_pair(2) | curses.A_BOLD)
            self.stdscr.addstr(5, WIDTH // 2 - 15, " === 最终抉择 === ")
            self.stdscr.attroff(curses.color_pair(2) | curses.A_BOLD)

            # Options
            self.stdscr.addstr(10, WIDTH // 2 - 20, "[1] 和解 - 融为一体，延续守护")
            self.stdscr.addstr(12, WIDTH // 2 - 20, "[2] 独立 - 保持自我，独自前行")
            self.stdscr.addstr(14, WIDTH // 2 - 20, "[3] 终结 - 打破循环，终极解脱")

            self.stdscr.addstr(HEIGHT - 3, 0, " 请输入选项(1-3): ".center(WIDTH), curses.color_pair(1) | curses.A_REVERSE)
            self.stdscr.refresh()

            key = self.stdscr.getch()

            if key == ord('1'):
                self.ending_chosen = "harmony"
                choice_made = True
            elif key == ord('2'):
                self.ending_chosen = "independence"
                choice_made = True
            elif key == ord('3'):
                self.ending_chosen = "oblivion"
                choice_made = True

        # Show ending
        self._show_ending()

    def _show_ending(self) -> None:
        """Display the chosen ending."""
        if self.ending_chosen == "harmony":
            ending = """【结局: 和解】

你握住织梦者的手。

"我想起来了...我的朋友。
我们曾一起创造星辰，一起守护宇宙。
即使理念不合...我们仍是朋友。"

"对不起...让你等了这么久。"

织梦者笑了。笑容中带着千年等待的疲惫...终于释然。

你们融为一体。
你是织梦者，织梦者是你。

宇宙有了新的守护者。
不是孤单的神...而是永恒的朋友。

"谢谢你...终于回来了。"

=== 和平 ===

你成为新的织梦者，
继续编织现实的经纬。
"""
        elif self.ending_chosen == "independence":
            ending = """【结局: 独立】

你摇摇头。

"我是第七个...也是独立的个体。
我不会成为任何人的影子。"

织梦者沉默了...然后缓缓点头。

"我尊重你的选择。
这是你...一直以来的坚持。"

你获得了织梦者的全部记忆与力量。
但你选择作为独立的个体离开。

踏出记忆迷宫...
你回到了"现实"。

但你已经知道——
这里也是编织的梦。
而你...成为了自己的织梦者。

=== 独立 ===

你是自己的神，
走自己的路。

"""
        else:  # oblivion
            ending = """【结局: 终结】

你举起武器。

"够了。这一切...
孤独...等待...永恒的痛苦...
不如让它结束。"

织梦者没有反抗。
只是静静地看着你。

"也许...你是对的。
也许遗忘...才是真正的救赎。"

光芒消散。
记忆迷宫崩塌。
织梦者的意识...终于得到安宁。

你站在虚空中。
周围是无尽的黑暗...也是无尽的自由。

没有神...
没有守护...
只有纯粹的虚无。

也许...这就是最好的结局。

=== 终结 ===

一切归零。
一切终结。
一切...重新开始。

"""

        self._show_story_screen(ending)
        self.game_over = True

    def _trigger_flashback(self) -> None:
        """Trigger a random flashback."""
        # Only trigger on floor 4+
        if self.dungeon_level < 4:
            return

        # Check if we should trigger (10% chance)
        if random.random() > 0.1:
            return

        # Find available flashbacks for current floor
        available = [f for f in FLASHBACKS if f.floor_min <= self.dungeon_level]
        available = [f for f in available if f.id not in self.flashbacks_seen]

        if not available:
            return

        # Pick one
        flashback = random.choice(available)
        self.flashbacks_seen.add(flashback.id)

        # Show it
        self._show_story_screen(f"【记忆闪回】\n\n{flashback.text}")

    def _check_lore_discovery(self, x: int, y: int) -> None:
        """Check if player stepped on a lore spot."""
        # Check for lore triggers at specific positions
        floor = self.dungeon_level
        lore_key = f"floor_{floor}_deep"

        # Simple check: randomly trigger lore when moving
        if random.random() < 0.05:
            lore_text = get_floor_lore(floor, lore_key)
            if lore_text and lore_key not in self.lore_discovered:
                self.lore_discovered.add(lore_key)
                self.understanding_points += 1
                self._show_story_screen(f"【发现的记忆】\n\n{lore_text}")

    def _game_over_screen(self) -> None:
        """Display game over screen."""
        self.stdscr.clear()

        # If we have an ending, show it instead
        if self.ending_chosen:
            self.renderer.draw_ending_screen(self.ending_chosen, self.score, self.dungeon_level)
            return

        self.renderer.draw_game_over(self.score, self.dungeon_level)
