"""
Story and lore data for the Memory Maze narrative.
"""

from typing import List, Dict, Optional
from dataclasses import dataclass


@dataclass
class LoreEntry:
    """Represents a piece of lore or story text."""
    location: str  # Where this lore appears (e.g., "floor_1_entrance")
    text: str
    trigger_condition: Optional[str] = None  # e.g., "after_boss"


@dataclass
class MemoryFragment:
    """A memory fragment obtained from defeating bosses."""
    floor: int
    title: str
    content: str
    revealed: bool = False


@dataclass
class Flashback:
    """A flashback memory triggered during gameplay."""
    id: str
    floor_min: int  # Minimum floor to trigger this
    text: str
    choices: Optional[Dict[str, str]] = None  # key -> choice text


# Floor themes and introductions
FLOOR_THEMES = {
    1: {
        "name": "诞生之厅",
        "subtitle": "The Cradle",
        "intro": "那是开始的地方...我第一次感受到光，感受到自己的存在。",
        "monster_hint": "最原初的造物...纯真而无知。",
    },
    2: {
        "name": "朋友们的森林",
        "subtitle": "The Grove",
        "intro": "我感到孤独...于是创造了他们。我第一批朋友。",
        "monster_hint": "他们渴望被记住...即使已被遗忘千年。",
    },
    3: {
        "name": "守护者圣殿",
        "subtitle": "The Sanctuary",
        "intro": "当黑暗来临...我们并肩作战。代价是沉重的。",
        "monster_hint": "他们是守护者...即使只剩残影。",
    },
    4: {
        "name": "堕落之城",
        "subtitle": "The Fallen City",
        "intro": "我想让一切永恒...却创造了永恒的痛苦。我是罪人。",
        "monster_hint": "扭曲的造物...是我傲慢的代价。",
    },
    5: {
        "name": "遗忘深渊",
        "subtitle": "The Void",
        "intro": "你...不是我的碎片。你是...背叛者。",
        "monster_hint": "被遗忘的真相...即将揭开。",
    },
    6: {
        "name": "终局之巅",
        "subtitle": "The Summit",
        "intro": "我在等你...我的朋友。我们之间的账...该清算了。",
        "monster_hint": "最终的对决...也是最终的和解。",
    },
}

# Lore entries by floor and location
LORE_ENTRIES = {
    # Floor 1 - The Cradle
    1: [
        LoreEntry(
            location="floor_1_entrance",
            text="【石碑】\n欢迎，遗忘之人。\n你为何来到此地？\n\n你踏着的每一步...都是我的记忆。",
        ),
        LoreEntry(
            location="floor_1_deep",
            text="【微弱的声音】\n那是开始的地方...\n我第一次感受到光，\n第一次意识到...我存在。",
        ),
        LoreEntry(
            location="floor_1_boss_defeat",
            text="【记忆碎片: 诞生】\n\n我诞生于虚无。\n没有形体，没有名字。\n只有纯粹的'创造'冲动。\n\n我做的第一件事...是创造光。\n不是为了照亮什么...只是为了证明我存在。",
        ),
    ],
    # Floor 2 - The Grove
    2: [
        LoreEntry(
            location="floor_2_entrance",
            text="【古老的壁画】\n七个身影...并肩而立。\n我是其一。\n\n那时候...我们仍是朋友。",
        ),
        LoreEntry(
            location="floor_2_deep",
            text="【迷雾中的声音】\n你...还记得我们吗？\n\n我是第六个...被你遗忘的伙伴。\n\n不...你不是我。\n你是...那逃离了我们的人。",
        ),
        LoreEntry(
            location="floor_2_boss_defeat",
            text="【记忆碎片: 羁绊】\n\n我创造了六位伙伴。\n我们一起编织星辰，塑造生命。\n那是我最幸福的时光。\n\n直到...他们一个个离去。\n有的战死，有的消逝，有的...被我遗忘。",
        ),
    ],
    # Floor 3 - The Sanctuary
    3: [
        LoreEntry(
            location="floor_3_entrance",
            text="【染血的盔甲】\n他们为了保护我创造的一切...\n一个接一个...倒下。\n\n我没有哭。\n因为我还不懂...什么是悲伤。",
        ),
        LoreEntry(
            location="floor_3_deep",
            text="【亡魂的低语】\n主人...我们不怪你。\n\n保护你...是我们的荣耀。\n\n只是...请不要忘记我们。\n即使在永恒的黑暗中...我们也永远守护着你。",
        ),
        LoreEntry(
            location="floor_3_boss_defeat",
            text="【记忆碎片: 守护】\n\n黑暗从裂缝中涌出。\n虚空的造物...要吞噬一切。\n\n我与伙伴们并肩作战。\n那场战争...持续了千年。\n\n他们一个接一个地倒下。\n最后...只剩下我。\n\n我学会了悲伤。\n代价是...永远的孤独。",
        ),
    ],
    # Floor 4 - The Fallen City
    4: [
        LoreEntry(
            location="floor_4_entrance",
            text="【崩塌的石柱】\n我做了什么？\n\n我想让造物永恒...\n消除死亡，消除痛苦。\n\n结果...我创造了永恒的怪物。\n永恒的痛苦。",
        ),
        LoreEntry(
            location="floor_4_deep",
            text="【扭曲的雕像】\n这就是傲慢的代价。\n我想成为神...比神更高。\n\n我的伙伴们...他们试图阻止我。\n\n我伤害了他们。\n这是我最后悔的事。",
        ),
        LoreEntry(
            location="floor_4_boss_defeat",
            text="【记忆碎片: 堕落】\n\n我变得强大...强大到傲慢。\n我修改物理法则，消除死亡。\n\n以为这是仁慈...其实是灾难。\n\n宇宙开始崩塌。\n我的造物...变成了怪物。\n\n我的朋友...为了阻止我...与我为战。\n\n那一天...我失去了最后的同伴。",
        ),
    ],
    # Floor 5 - The Void
    5: [
        LoreEntry(
            location="floor_5_entrance",
            text="【织梦者的声音】\n你...不是我的一部分。\n\n你是...第七个。\n\n你忘记了吗？\n你曾经...是我们的兄弟。",
        ),
        LoreEntry(
            location="floor_5_deep",
            text="【破碎的记忆】\n\n画面闪烁——\n\n七道光芒...并肩作战。\n\n然后...其中一道...转向了我。。\n\n不...那是我吗？\n\n为什么...我会在攻击你？",
        ),
        LoreEntry(
            location="floor_5_boss_defeat",
            text="【记忆碎片: 背叛】\n\n你是第七个...我创造的编织者。\n\n我们曾是最好的朋友。\n\n但当我变得傲慢...你试图阻止我。\n\n我们大战...天崩地裂。\n\n你死了。\n我...也差不多。。\n\n我保存了你的灵魂。\n把你投入轮回...希望你有一天能理解我。",
        ),
    ],
    # Floor 6 - The Summit
    6: [
        LoreEntry(
            location="floor_6_entrance",
            text="【织梦者】\n你终于来了。\n\n我等了你...一千年。\n\n记忆迷宫不是考验。\n是我...想再见你一面。",
        ),
        LoreEntry(
            location="floor_6_deep",
            text="【最终的真相】\n\n我早已死亡。\n现在的我...只是残留意识的回响。\n\n我创造这个迷宫...不是为了考验谁。\n是为了等你回来。\n\n我的朋友。\n我的敌人。\n我的...半身。",
        ),
    ],
}

# Memory fragments obtained from bosses
MEMORY_FRAGMENTS = {
    1: MemoryFragment(
        floor=1,
        title="诞生 - The Beginning",
        content="""我诞生于虚无。
没有形体，没有名字。
只有纯粹的"创造"冲动。

我做的第一件事...是创造光。
不是为了照亮什么...
只是为了证明我存在。

这就是一切的开始。
"""
    ),
    2: MemoryFragment(
        floor=2,
        title="羁绊 - The Bonds",
        content="""我创造了六位伙伴。
我们一起编织星辰，塑造生命。

那是我最幸福的时光。

我们各有分工：
创造光、塑造形、赋予生命...
我们是一体。

直到...
他们一个个离去。
"""
    ),
    3: MemoryFragment(
        floor=3,
        title="守护 - The Sacrifice",
        content="""黑暗从裂缝中涌出。
那是虚空...要吞噬所有的虚空。

我与伙伴们并肩作战。
那场战争...持续了千年。

他们一个接一个地倒下。
第一个...为了保护我。
第二个...为了封印裂缝。
第三个...第四个...

最后...只剩下我。

我学会了悲伤。
"""
    ),
    4: MemoryFragment(
        floor=4,
        title="堕落 - The Fall",
        content="""我想让一切永恒。
消除死亡，消除痛苦。

这是仁慈...还是傲慢？

我修改了法则。
我创造了"不朽"的造物。

但不朽...不等于幸福。
它们在永恒中扭曲...
变成了怪物。

我的伙伴们...试图阻止我。
我伤害了他们。

这是我最后悔的事。
"""
    ),
    5: MemoryFragment(
        floor=5,
        title="背叛 - The Betrayal",
        content="""你是第七个。
我最后的伙伴。

我们曾是最好的朋友。
一起创造...一起战斗...一起悲伤。

但当我变得傲慢...
你试图阻止我。

我们理念不同。
你相信...造物自有其命运。
我相信...我可以改进一切。

那一天...
我们大打出手。

天崩地裂。
你死了。
我也...快了。

我保存了你的灵魂。
把记忆清空...
把你投入轮回。

我等你...
等了你一千年。
"""
    ),
}

# Flashback sequences triggered during gameplay
FLASHBACKS = [
    Flashback(
        id="flashback_1",
        floor_min=4,
        text="""【记忆碎片闪过】

你看到一个身影...
自己在半空中...
手持光芒...

那是...一千年前？

"你疯了！"
"这样做会毁了一切！"

你在说什么？
那是谁的声音？

画面破碎...
"""
    ),
    Flashback(
        id="flashback_2",
        floor_min=4,
        text="""【头痛欲裂】

"不...这不对..."
"你不懂..."

你是谁？
我到底是谁？

黑暗中有光...
有两道光...
在碰撞...
"""
    ),
    Flashback(
        id="flashback_3",
        floor_min=5,
        text="""【完全的记忆】

七道光芒...
曾经并肩...

一道...变成了敌人。
不...

是我？
是我攻击了他？

"对不起..."
"但我必须阻止你..."

好熟悉的声音...
好熟悉的...
悲伤...
"""
    ),
]

# Boss dialogue by floor
BOSS_DIALOGUE = {
    1: {
        "intro": "我是一切的开始...也是最纯粹的造物。你想伤害我的造物主？",
        "defeat": "我感受到了...织梦者的记忆在流动。原来如此...你是为此而来。",
    },
    2: {
        "intro": "我是被遗忘的第六个...不记得我了吗？我们的羁绊...就这么容易被遗忘？",
        "defeat": "谢谢你...终于有人记得我们了。这是...我的荣幸。",
    },
    3: {
        "intro": "守护者的意志...永不消逝。即使只剩残影...也要保护主人。",
        "defeat": "主人...我们完成了使命...现在...可以休息了...",
    },
    4: {
        "intro": "看看你做了什么！扭曲...痛苦...永恒的折磨！这是你想要的吗？",
        "defeat": "也许...你是对的。我们不能干涉...造物的命运...",
    },
    5: {
        "intro": "你终于想起来了...第七个。我是第五个...死在你手里。",
        "defeat": "杀了我...你就能见到织梦者了。他在最深处...等着你。",
    },
    6: {
        "intro": "我的朋友。你终于来了。我们之间的账...该清算了。",
        "harmony": "你愿意原谅我...谢谢你。我的朋友。",
        "independence": "你选择独自前行...这是你的选择。我尊重。",
        "oblivion": "你选择终结一切...也许这是对的。也许遗忘...才是真正的救赎。",
    },
}

# Understanding points for endings
# Positive choices increase understanding
UNDERSTANDING_POINTS = {
    "spare_monster": 1,  # Show mercy
    "read_lore": 1,      # Read the lore
    "help_spirit": 2,    # Help lost spirits
    "attack_weaver": -1, # Attack without listening
    "rush": -1,          # Rush through without exploring
}


def get_floor_lore(floor: int, location: str) -> Optional[str]:
    """Get lore text for a specific floor and location."""
    entries = LORE_ENTRIES.get(floor, [])
    for entry in entries:
        if entry.location == location:
            return entry.text
    return None


def get_memory_fragment(floor: int) -> Optional[MemoryFragment]:
    """Get memory fragment for a floor."""
    return MEMORY_FRAGMENTS.get(floor)


def get_boss_dialogue(floor: int, dialogue_type: str) -> Optional[str]:
    """Get boss dialogue."""
    floor_dialogue = BOSS_DIALOGUE.get(floor, {})
    return floor_dialogue.get(dialogue_type)
