"""
Map generation and management.
"""

import random
from typing import List

from src.constants import (
    MAX_ROOMS, MIN_ROOM_SIZE, MAX_ROOM_SIZE,
    VIEW_RADIUS, MONSTER_TEMPLATES
)
from src.entities import Entity, Room, EntityType
from src.data import MOVE_LIBRARY, EQUIPMENT_LIBRARY, INITIAL_MOVES


class MapGenerator:
    """Handles dungeon map generation."""

    def __init__(
        self,
        map_width: int,
        map_height: int,
        dungeon_level: int,
    ) -> None:
        self.map_width = map_width
        self.map_height = map_height
        self.dungeon_level = dungeon_level
        self.map_data: List[List[str]] = []
        self.visible: List[List[bool]] = []
        self.explored: List[List[bool]] = []
        self.rooms: List[Room] = []
        self.entities: List[Entity] = []
        self.monsters: List[Entity] = []
        self.items: List[Entity] = []

    def generate(self) -> None:
        """Generate a new dungeon."""
        self._init_map()
        self._generate_rooms()
        self._generate_monsters()
        self._generate_items()
        self._generate_healers()

    def _init_map(self) -> None:
        """Initialize empty map."""
        self.map_data = [
            [EntityType.WALL.value for _ in range(self.map_width)]
            for _ in range(self.map_height)
        ]
        self.visible = [[False for _ in range(self.map_width)]
                       for _ in range(self.map_height)]
        self.explored = [[False for _ in range(self.map_width)]
                        for _ in range(self.map_height)]
        self.rooms = []
        self.entities = []
        self.monsters = []
        self.items = []

    def _generate_rooms(self) -> None:
        """Generate rooms and corridors."""
        for _ in range(MAX_ROOMS):
            w = random.randint(MIN_ROOM_SIZE, MAX_ROOM_SIZE)
            h = random.randint(MIN_ROOM_SIZE, MAX_ROOM_SIZE)
            x = random.randint(1, self.map_width - w - 1)
            y = random.randint(1, self.map_height - h - 1)

            new_room = Room(x, y, x + w, y + h)

            if self._rooms_overlap(new_room):
                continue

            self._create_room(new_room)

            if self.rooms:
                self._connect_rooms(self.rooms[-1], new_room)

            self.rooms.append(new_room)

    def _rooms_overlap(self, room: Room) -> bool:
        """Check if room overlaps with existing rooms."""
        for r in self.rooms:
            if (room.x1 <= r.x2 and room.x2 >= r.x1 and
                room.y1 <= r.y2 and room.y2 >= r.y1):
                return True
        return False

    def _create_room(self, room: Room) -> None:
        """Create a room in the map."""
        for y in range(room.y1, room.y2):
            for x in range(room.x1, room.x2):
                self.map_data[y][x] = EntityType.FLOOR.value

    def _connect_rooms(self, room1: Room, room2: Room) -> None:
        """Connect two rooms with a tunnel."""
        center1 = room1.center
        center2 = room2.center

        if random.random() > 0.5:
            self._create_h_tunnel(center1[0], center2[0], center1[1])
            self._create_v_tunnel(center1[1], center2[1], center2[0])
        else:
            self._create_v_tunnel(center1[1], center2[1], center1[0])
            self._create_h_tunnel(center1[0], center2[0], center2[1])

    def _create_h_tunnel(self, x1: int, x2: int, y: int) -> None:
        """Create horizontal tunnel."""
        for x in range(min(x1, x2), max(x1, x2) + 1):
            if 0 <= y < self.map_height and 0 <= x < self.map_width:
                if self.map_data[y][x] == EntityType.WALL.value:
                    self.map_data[y][x] = EntityType.FLOOR.value

    def _create_v_tunnel(self, y1: int, y2: int, x: int) -> None:
        """Create vertical tunnel."""
        for y in range(min(y1, y2), max(y1, y2) + 1):
            if 0 <= y < self.map_height and 0 <= x < self.map_width:
                if self.map_data[y][x] == EntityType.WALL.value:
                    self.map_data[y][x] = EntityType.FLOOR.value

    def _generate_monsters(self) -> None:
        """Spawn monsters in rooms."""
        for room in self.rooms[1:]:
            if random.random() < 0.7:
                mx = random.randint(room.x1 + 1, room.x2 - 2)
                my = random.randint(room.y1 + 1, room.y2 - 2)

                if self.map_data[my][mx] == EntityType.FLOOR.value:
                    self._spawn_monster(mx, my)

    def _spawn_monster(self, x: int, y: int) -> None:
        """Spawn a single monster."""
        level = self.dungeon_level
        idx = min(len(MONSTER_TEMPLATES) - 1,
                  random.randint(0, level - 1) + random.randint(0, 1))
        name, hp, atk, dfs, gold, mlevel, exp, move_names, speed = MONSTER_TEMPLATES[idx]

        moves = []
        for move_name in move_names:
            if move_name in MOVE_LIBRARY:
                moves.append(MOVE_LIBRARY[move_name].__copy__())

        # Assign unique character based on monster type
        monster_chars = {
            'Slime': 's',
            'Goblin': 'g',
            'Skeleton': 'k',
            'Orc': 'O',
        }
        monster_char = monster_chars.get(name, 'M')

        monster = Entity(
            x=x,
            y=y,
            char=monster_char,
            name=name,
            hp=hp + level * 5,
            max_hp=hp + level * 5,
            attack=atk + level,
            defense=dfs,
            gold=gold + level * 5,
            level=mlevel + level // 2,
            exp=exp + level * 10,
            max_exp=100 + level * 20,
            speed=speed,
            move_counter=random.randint(0, speed - 1),  # Random offset so monsters don't move in sync
            moves=moves
        )
        self.monsters.append(monster)
        self.entities.append(monster)

    def _generate_items(self) -> None:
        """Spawn items in rooms."""
        for room in self.rooms:
            if random.random() < 0.5:
                ix = random.randint(room.x1 + 1, room.x2 - 2)
                iy = random.randint(room.y1 + 1, room.y2 - 2)

                if self.map_data[iy][ix] == EntityType.FLOOR.value:
                    if not any(e.x == ix and e.y == iy for e in self.entities):
                        self._spawn_item(ix, iy)

    def _spawn_item(self, x: int, y: int) -> None:
        """Spawn a single item."""
        roll = random.random()

        if roll < 0.5:
            gold_amount = random.randint(5, 20) * self.dungeon_level
            item = Entity(
                x=x, y=y,
                char=EntityType.GOLD.value,
                name="金币",
                gold=gold_amount
            )
        else:
            item = self._spawn_equipment(x, y)

        if item:
            self.items.append(item)
            self.entities.append(item)

    def _spawn_equipment(self, x: int, y: int) -> Entity:
        """Spawn equipment at location."""
        level = self.dungeon_level
        rarity = self._select_rarity(level)

        available = [e for e in EQUIPMENT_LIBRARY.values() if e.rarity == rarity]
        if not available:
            available = list(EQUIPMENT_LIBRARY.values())

        equip = random.choice(available)

        return Entity(
            x=x, y=y,
            char=EntityType.EQUIPMENT.value,
            name=equip.name,
            equipment=equip
        )

    def _generate_healers(self) -> None:
        """Spawn healers in rooms for purchasing HP."""
        for room in self.rooms:
            # 30% chance to spawn a healer in each room
            if random.random() < 0.3:
                hx = random.randint(room.x1 + 1, room.x2 - 2)
                hy = random.randint(room.y1 + 1, room.y2 - 2)

                if self.map_data[hy][hx] == EntityType.FLOOR.value:
                    if not any(e.x == hx and e.y == hy for e in self.entities):
                        healer = Entity(
                            x=hx, y=hy,
                            char=EntityType.HEALER.value,
                            name="治疗师",
                            hp=0,
                            max_hp=0,
                            gold=0
                        )
                        self.entities.append(healer)

    def _select_rarity(self, level: int) -> int:
        """Select equipment rarity based on level."""
        weights_config = [
            ((1, 2), [(1, 70), (2, 25), (3, 5), (4, 0)]),
            ((3, 5), [(1, 50), (2, 35), (3, 13), (4, 2)]),
            ((6, 10), [(1, 30), (2, 40), (3, 25), (4, 5)]),
            ((11, float('inf')), [(1, 20), (2, 35), (3, 30), (4, 15)]),
        ]

        for (min_lvl, max_lvl), weights in weights_config:
            if min_lvl <= level <= max_lvl:
                roll = random.randint(1, 100)
                cumulative = 0
                for rarity, weight in weights:
                    cumulative += weight
                    if roll <= cumulative:
                        return rarity
        return 1

    def add_stairs(self) -> None:
        """Add stairs to the last room."""
        if self.rooms:
            last_room = self.rooms[-1]
            stairs_x, stairs_y = last_room.center
            self.map_data[stairs_y][stairs_x] = EntityType.STAIRS.value

    def add_pp_fountains(self) -> None:
        """Add PP fountains to random rooms (excluding first and last)."""
        if len(self.rooms) > 2:
            # Add 1-2 PP fountains in random rooms
            num_fountains = random.randint(1, 2)
            # Select random rooms (excluding first and last)
            available_rooms = self.rooms[1:-1]
            for _ in range(num_fountains):
                if not available_rooms:
                    break
                room = random.choice(available_rooms)
                available_rooms.remove(room)
                # Place in random position within room
                fx = random.randint(room.x1 + 1, room.x2 - 2)
                fy = random.randint(room.y1 + 1, room.y2 - 2)
                # Only place on floor tiles
                if self.map_data[fy][fx] == EntityType.FLOOR.value:
                    self.map_data[fy][fx] = EntityType.PP_FOUNTAIN.value

    def get_start_position(self) -> tuple[int, int]:
        """Get player starting position."""
        return self.rooms[0].center if self.rooms else (1, 1)


class FieldOfView:
    """Handles field of view calculations."""

    def __init__(self, map_data: List[List[str]], map_width: int, map_height: int) -> None:
        self.map_data = map_data
        self.map_width = map_width
        self.map_height = map_height
        # Persist explored tiles across FOV updates
        self.explored: List[List[bool]] = [
            [False for _ in range(map_width)]
            for _ in range(map_height)
        ]

    def compute(
        self,
        player_x: int,
        player_y: int,
        radius: int,
    ) -> tuple[List[List[bool]], List[List[bool]]]:
        """Compute visible and explored tiles."""
        visible = [[False for _ in range(self.map_width)]
                  for _ in range(self.map_height)]
        # Return a copy of explored for rendering, but persist the original
        explored = [row[:] for row in self.explored]

        for y in range(self.map_height):
            for x in range(self.map_width):
                if abs(x - player_x) + abs(y - player_y) <= radius:
                    if self._can_see(player_x, player_y, x, y):
                        visible[y][x] = True
                        # Mark as explored and persist
                        self.explored[y][x] = True
                        explored[y][x] = True

        return visible, explored

    def _can_see(self, x1: int, y1: int, x2: int, y2: int) -> bool:
        """Check if there's line of sight using Bresenham's algorithm."""
        dx = abs(x2 - x1)
        dy = abs(y2 - y1)
        sx = 1 if x1 < x2 else -1
        sy = 1 if y1 < y2 else -1
        err = dx - dy

        x, y = x1, y1
        while True:
            if x == x2 and y == y2:
                return True
            if self.map_data[y][x] == EntityType.WALL.value:
                return False
            e2 = 2 * err
            if e2 > -dy:
                err -= dy
                x += sx
            if e2 < dx:
                err += dx
                y += sy
