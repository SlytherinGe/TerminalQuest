"""
Rendering and UI components.
"""

import curses
from typing import List, Dict, Optional

from src.constants import WIDTH, HEIGHT, MONSTER_ART
from src.entities import Entity, EntityType


class Renderer:
    """Handles all rendering and UI display."""

    def __init__(self, stdscr: curses.window) -> None:
        self.stdscr = stdscr
        self._init_colors()

    def _init_colors(self) -> None:
        """Initialize color pairs."""
        curses.start_color()
        curses.init_pair(1, curses.COLOR_WHITE, curses.COLOR_BLACK)
        curses.init_pair(2, curses.COLOR_RED, curses.COLOR_BLACK)
        curses.init_pair(3, curses.COLOR_GREEN, curses.COLOR_BLACK)
        curses.init_pair(4, curses.COLOR_YELLOW, curses.COLOR_BLACK)
        curses.init_pair(5, curses.COLOR_CYAN, curses.COLOR_BLACK)
        curses.init_pair(6, curses.COLOR_MAGENTA, curses.COLOR_BLACK)

        self.color_wall = curses.color_pair(1)
        self.color_floor = curses.color_pair(1)
        self.color_player = curses.color_pair(5) | curses.A_BOLD
        self.color_monster = curses.color_pair(2) | curses.A_BOLD
        self.color_gold = curses.color_pair(4) | curses.A_BOLD
        self.color_potion = curses.color_pair(3) | curses.A_BOLD
        self.color_stairs = curses.color_pair(6) | curses.A_BOLD
        self.color_pp_fountain = curses.color_pair(5) | curses.A_BOLD  # 蓝色代表 PP

    def draw_map(
        self,
        map_data: List[List[str]],
        visible: List[List[bool]],
        explored: List[List[bool]],
        entities: List[Entity],
        player: Entity,
        map_width: int,
        map_height: int,
    ) -> None:
        """Draw the game map."""
        # Clear the map area first
        for y in range(map_height):
            for x in range(map_width):
                if visible[y][x]:
                    self._draw_visible_tile(x, y, map_data, entities)
                elif explored[y][x]:
                    self._draw_explored_tile(x, y, map_data)
                else:
                    # Leave unexplored areas blank (no dots)
                    self.stdscr.addch(y + 2, x, ' ', curses.color_pair(1))

        # Draw player
        self.stdscr.addch(player.y + 2, player.x, player.char, self.color_player)

    def _draw_visible_tile(
        self,
        x: int,
        y: int,
        map_data: List[List[str]],
        entities: List[Entity],
    ) -> None:
        """Draw a visible tile."""
        char = map_data[y][x]
        if char == EntityType.WALL.value:
            color = self.color_wall
        elif char == EntityType.FLOOR.value:
            color = self.color_floor
        elif char == EntityType.STAIRS.value:
            color = self.color_stairs
        elif char == EntityType.PP_FOUNTAIN.value:
            color = self.color_pp_fountain
        else:
            color = self.color_wall

        # Check for entities
        for entity in entities:
            if entity.x == x and entity.y == y:
                if entity.char == EntityType.MONSTER.value:
                    char = entity.char
                    color = self.color_monster
                elif entity.char == EntityType.GOLD.value:
                    char = entity.char
                    color = self.color_gold
                elif entity.char == EntityType.POTION.value:
                    char = entity.char
                    color = self.color_potion
                break

        self.stdscr.addch(y + 2, x, char, color)

    def _draw_explored_tile(
        self,
        x: int,
        y: int,
        map_data: List[List[str]],
    ) -> None:
        """Draw an explored but not visible tile."""
        char = map_data[y][x]
        dim = curses.A_DIM

        if char == EntityType.WALL.value:
            self.stdscr.addch(y + 2, x, char, curses.color_pair(1) | dim)
        elif char == EntityType.FLOOR.value:
            self.stdscr.addch(y + 2, x, char, curses.color_pair(1) | dim)
        elif char == EntityType.STAIRS.value:
            self.stdscr.addch(y + 2, x, char, curses.color_pair(6) | dim)
        elif char == EntityType.PP_FOUNTAIN.value:
            self.stdscr.addch(y + 2, x, char, curses.color_pair(5) | dim)

    def draw_ui(
        self,
        player: Entity,
        dungeon_level: int,
        score: int,
        message: str,
        total_stats: Dict[str, int],
        equip_bonus: Dict[str, int],
    ) -> None:
        """Draw the game UI."""
        # Status bar
        self.stdscr.attron(curses.color_pair(1) | curses.A_REVERSE)
        status = (f" 地牢:{dungeon_level} | 玩家Lv.{player.level} | "
                  f"HP:{player.hp}/{total_stats['max_hp']} | "
                  f"攻击:{total_stats['attack']}(+{equip_bonus['attack']}) | "
                  f"防御:{total_stats['defense']}(+{equip_bonus['defense']}) | "
                  f"金:{player.gold} ")
        self.stdscr.addstr(0, 0, status.ljust(WIDTH - 1))
        self.stdscr.attroff(curses.color_pair(1) | curses.A_REVERSE)

        # Experience bar
        exp_bar = self._create_hp_bar(player.exp, player.max_exp)
        self.stdscr.addstr(1, 0, f"经验: {player.exp}/{player.max_exp} {exp_bar}".ljust(WIDTH - 1))

        # Message bar
        self.stdscr.attron(curses.color_pair(1) | curses.A_REVERSE)
        msg = message[:WIDTH - 2] if message else " 按方向键或WASD移动，楼梯(>)向下层，撞到怪物(M)进入战斗"
        self.stdscr.addstr(HEIGHT - 2, 0, msg.ljust(WIDTH - 1))
        self.stdscr.attroff(curses.color_pair(1) | curses.A_REVERSE)

        # Bottom hint
        hint = " [WASD/方向键]移动  [F]使用药水  [Q]退出 "
        self.stdscr.addstr(HEIGHT - 1, 0, hint, curses.color_pair(1))

    def draw_battle_screen(
        self,
        monster: Entity,
        player: Entity,
        player_stats: Dict[str, int],
        selected_index: int,
        messages: List[str],
    ) -> None:
        """Draw the battle interface."""
        # Top background
        for x in range(WIDTH):
            self.stdscr.addch(0, x, ' ', curses.color_pair(1))
            self.stdscr.addch(1, x, ' ', curses.color_pair(1))

        # Monster info
        monster_hp_bar = self._create_hp_bar(monster.hp, monster.max_hp)
        self.stdscr.addstr(1, 2, f"{monster.name} Lv.{monster.level}", curses.color_pair(2) | curses.A_BOLD)
        self.stdscr.addstr(2, 2, f"HP: {monster.hp}/{monster.max_hp} {monster_hp_bar}")
        self.stdscr.addstr(3, 2, f"攻击: {monster.attack}    防御: {monster.defense}")

        # Draw monster ASCII art
        art = MONSTER_ART.get(monster.name, [])
        art_x = WIDTH - 15
        art_y = 1
        for i, line in enumerate(art):
            if art_y + i < HEIGHT - 2:
                self.stdscr.addstr(art_y + i, art_x, line, curses.color_pair(2) | curses.A_BOLD)

        # Divider
        for x in range(WIDTH):
            self.stdscr.addch(5, x, '-', curses.color_pair(1))

        # Player info
        player_hp_bar = self._create_hp_bar(player.hp, player_stats['max_hp'])
        self.stdscr.addstr(HEIGHT - 10, 2, f"玩家 Lv.{player.level}", curses.color_pair(5) | curses.A_BOLD)
        self.stdscr.addstr(HEIGHT - 9, 2, f"HP: {player.hp}/{player_stats['max_hp']} {player_hp_bar}")
        self.stdscr.addstr(
            HEIGHT - 8, 2,
            f"攻击: {player_stats['attack']}  防御: {player_stats['defense']}  经验: {player.exp}/{player.max_exp}"
        )

        # Divider
        for x in range(WIDTH):
            self.stdscr.addch(HEIGHT - 7, x, '-', curses.color_pair(1))

        # Move menu
        menu_start_y = HEIGHT - 6
        self.stdscr.addstr(menu_start_y, 2, "选择招式:", curses.color_pair(4) | curses.A_BOLD)

        for i, move in enumerate(player.moves):
            y = menu_start_y + 1 + i
            if y >= HEIGHT - 2:
                break

            prefix = ">" if i == selected_index else " "
            pp_str = f"PP:{move.pp}/{move.max_pp}"
            type_str = move.move_type.value
            move_info = f"{prefix} {i+1}. {move.name} (威力:{move.power} {type_str}) {pp_str}"

            if i == selected_index:
                self.stdscr.addstr(y, 2, move_info, curses.color_pair(4) | curses.A_BOLD)
            else:
                self.stdscr.addstr(y, 2, move_info, curses.color_pair(1))

        # Bottom hint
        hint = " [WASD]选择  [Enter]攻击  [Q]逃跑 "
        self.stdscr.addstr(HEIGHT - 1, 0, hint, curses.color_pair(1) | curses.A_REVERSE)

        # Battle messages
        msg_start_y = 7
        for i, msg in enumerate(messages[-4:]):
            if msg_start_y + i < HEIGHT - 12:
                self.stdscr.addstr(msg_start_y + i, 2, msg[:WIDTH - 4], curses.color_pair(1))

        self.stdscr.refresh()

    def draw_game_over(self, score: int, dungeon_level: int) -> None:
        """Draw game over screen."""
        center_x = WIDTH // 2
        center_y = HEIGHT // 2

        self.stdscr.addstr(center_y - 4, center_x - 10, "===== 游戏结束 =====", curses.color_pair(2) | curses.A_BOLD)
        self.stdscr.addstr(center_y - 2, center_x - 8, f"最终分数: {score}")
        self.stdscr.addstr(center_y, center_x - 10, f"到达层数: {dungeon_level}")
        self.stdscr.addstr(center_y + 2, center_x - 15, "按任意键退出游戏...")

        self.stdscr.refresh()
        self.stdscr.getch()

    def _create_hp_bar(self, current: int, maximum: int) -> str:
        """Create an HP bar string."""
        bar_length = 20
        filled = int(bar_length * current / maximum) if maximum > 0 else 0
        bar = "█" * filled + "░" * (bar_length - filled)
        return f"[{bar}]"

    def draw_ending_screen(self, ending_type: str, score: int, dungeon_level: int) -> None:
        """Draw ending screen."""
        self.stdscr.erase()

        # Determine title based on ending
        ending_titles = {
            "harmony": "【和解】- 融为一体",
            "independence": "【独立】- 独自前行",
            "oblivion": "【终结】- 终极解脱",
        }
        title = ending_titles.get(ending_type, "【结束】")

        center_x = WIDTH // 2
        center_y = HEIGHT // 2

        self.stdscr.attron(curses.color_pair(5) | curses.A_BOLD)
        self.stdscr.addstr(center_y - 6, center_x - 12, "===== 游戏通关 =====")
        self.stdscr.attroff(curses.color_pair(5) | curses.A_BOLD)

        self.stdscr.addstr(center_y - 3, center_x - len(title) // 2, title, curses.color_pair(4) | curses.A_BOLD)
        self.stdscr.addstr(center_y, center_x - 8, f"最终分数: {score}")
        self.stdscr.addstr(center_y + 2, center_x - 10, f"探索层数: {dungeon_level}")

        if ending_type == "harmony":
            self.stdscr.addstr(center_y + 5, center_x - 12, "你成为了新的织梦者...")
            self.stdscr.addstr(center_y + 6, center_x - 10, "宇宙的守护者...")
        elif ending_type == "independence":
            self.stdscr.addstr(center_y + 5, center_x - 10, "你带着记忆离开...")
            self.stdscr.addstr(center_y + 6, center_x - 12, "成为了自己的神...")
        else:
            self.stdscr.addstr(center_y + 5, center_x - 8, "一切归于虚无...")
            self.stdscr.addstr(center_y + 6, center_x - 12, "也许这是新的开始...")

        self.stdscr.addstr(center_y + 10, center_x - 15, "感谢游玩《记忆迷宫》！")
        self.stdscr.addstr(center_y + 12, center_x - 12, "按任意键退出...")

        self.stdscr.refresh()
        self.stdscr.getch()
