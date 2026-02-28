# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

This is a terminal-based roguelike dungeon adventure game written in Python using the `curses` library. It features ASCII character graphics, procedurally generated dungeons, turn-based combat, and progressive difficulty across dungeon levels.

## Running the Game

```bash
python3 game.py
```

The game requires a terminal that supports curses (most modern terminals work).

## Controls

- **WASD** or **Arrow Keys**: Move
- **F**: Use health potion
- **Q**: Quit game

## Code Architecture

The game is a single-file Python application (`game.py`) with the following main components:

### Core Classes

- **`Entity`** (dataclass): Represents any entity on the map (player, monsters, items). Contains position, stats (HP, attack, defense), and rendering properties.

- **`Room`** (dataclass): Represents a dungeon room with bounds and helper properties (center, width, height).

- **`Game`** (class): Main game engine containing:
  - Map generation (`generate_dungeon`, `create_room`, `create_h_tunnel`, `create_v_tunnel`)
  - Entity spawning (`spawn_monsters`, `spawn_items`)
  - Field of view (`update_fov`, `can_see` - uses Bresenham's line algorithm)
  - Rendering (`draw_map`, `draw_ui`, `render`)
  - Game loop and input handling (`run`)
  - Combat system (`combat`, `monster_attack`, `monster_turn`)

### Game Constants

- Map size: 80x24 (with 4 lines for UI)
- Room dimensions: 4-10 tiles
- Max rooms: 10
- View radius: 6 tiles

### Monster Progression

Monsters scale with dungeon level:
- **Slime** (level 1): 20 HP, 3 attack
- **Goblin** (level 1-2): 30 HP, 5 attack
- **Skeleton** (level 2-3): 40 HP, 7 attack
- **Orc** (level 3+): 50 HP, 10 attack

### Key Design Patterns

- **Entity-Component**: Entities are data containers; the Game class manages all logic
- **Turn-based**: Player moves, then all monsters take their turn
- **FOV System**: Visibility computed using line-of-sight with wall blocking
- **Dungeon Generation**: Binary Space Partitioning-style room placement with corridor connections
