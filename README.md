# Terminal Quest (记忆迷宫)

A terminal-based roguelike dungeon adventure game with ASCII graphics, turn-based combat, and an immersive storyline.

![Python](https://img.shields.io/badge/Python-3.6+-blue.svg)
![License](https://img.shields.io/badge/License-MIT-green.svg)
![Platform](https://img.shields.io/badge/Platform-Linux%20%7C%20macOS%20%7C%20Windows-lightgrey.svg)

## English | [中文](#中文)

### Description

Terminal Quest is a classic roguelike game that runs entirely in your terminal. Explore procedurally generated dungeons, battle monsters, collect equipment, and uncover the mystery of your lost memories.

### Features

- **Procedural Dungeon Generation** - Every floor is uniquely generated with rooms and corridors
- **Turn-Based Combat** - Strategic battle system with unique monster moves and dialogue
- **Equipment System** - Collect and equip weapons, armor, and accessories
- **Progressive Difficulty** - Monsters and loot scale with dungeon depth
- **Story & Lore** - Discover fragments of memory as you descend deeper
- **ASCII Graphics** - Retro terminal aesthetic with monster ASCII art

### Requirements

- Python 3.6+
- A terminal that supports curses (most modern terminals)

### Installation

```bash
# Clone the repository
git clone https://github.com/yourusername/terminal-quest.git
cd terminal-quest
```

### Running the Game

**Linux / macOS:**
```bash
python3 game.py
```

**Windows:**
```bash
# Install windows-curses first
pip install windows-curses
python game.py
```

Or use the setup script:
```bash
python setup.py
```

### Controls

- **WASD** or **Arrow Keys**: Move
- **F**: Use health potion
- **Enter / Space**: Select move in battle
- **Q**: Quit game

### Gameplay Preview

```
  _______________________
 |  @   .   .   .   S   |
 |  .   #######   .   . |
 |  .   #     #   .   . |
 |  .   #  $  #   .   . |
 |  .   #     #   .   . |
 |  .   #######   .   . |
 |  .   .   .   .   >   |
 |_______________________|

@ = Player  S = Slime  $ = Gold  > = Stairs
```

### Project Structure

```
terminal-quest/
├── game.py              # Main entry point
├── src/
│   ├── game.py          # Game engine
│   ├── entities.py     # Entity classes (Player, Monster, Item)
│   ├── map.py          # Dungeon generation & FOV
│   ├── combat.py       # Battle system
│   ├── renderer.py     # Terminal rendering
│   ├── constants.py    # Game configuration
│   ├── data.py         # Game data
│   └── story.py        # Story & lore content
├── setup.py            # Windows setup script
└── README.md
```

### Monster Types

| Monster | Dungeon Level | HP | Attack |
|---------|---------------|-----|--------|
| Slime   | 1             | 20 | 3      |
| Goblin  | 1-2           | 30 | 5      |
| Skeleton| 2-3           | 40 | 7      |
| Orc     | 3+            | 50 | 10     |

### License

MIT License - Feel free to use, modify, and distribute.

---

## 中文

### 游戏简介

Terminal Quest（记忆迷宫）是一款经典的终端roguelike游戏。探索程序生成的地牢，击败怪物，收集装备，揭开你失去记忆的秘密。

### 游戏特性

- **程序生成地牢** - 每层地牢都是随机生成的，包含房间和走廊
- **回合制战斗** - 策略性战斗系统，怪物有独特的招式和对话
- **装备系统** - 收集并装备武器、护甲和饰品
- **渐进难度** - 怪物和战利品随地牢深度递增
- **剧情与lore** - 深入地牢时发现记忆碎片
- **ASCII图形** - 复古终端风格，带有怪物ASCII艺术

### 运行方式

详见上方英文说明。

### 故事背景

你发现自己身处神秘的地牢中。随着深入探索，你将逐渐揭开自己的真实身份...

这是一个关于记忆、友谊与救赎的故事。

### 贡献

欢迎提交 Pull Request！

### 许可证

MIT 许可证 - 自由使用、修改和分发。
