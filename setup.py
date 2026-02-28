#!/usr/bin/env python3
"""
Memory Maze - Setup Script

Install dependencies and run the game.
"""

import sys
import subprocess


def install_dependencies():
    """Install required dependencies."""
    print("检查依赖...")

    # Check if on Windows
    if sys.platform == "win32":
        print("检测到 Windows，尝试安装 windows-curses...")
        try:
            subprocess.check_call([sys.executable, "-m", "pip", "install", "windows-curses"])
            print("✓ windows-curses 安装成功!")
        except subprocess.CalledProcessError:
            print("✗ 安装失败，请手动运行: pip install windows-curses")
    else:
        print("✓ 检测到 Linux/macOS，无需额外依赖")

    print("\n依赖检查完成!")
    print("运行游戏: python3 game.py")


def run_game():
    """Run the game directly."""
    try:
        import curses
        exec(open("game.py").read())
    except ImportError:
        print("错误: 缺少 curses 库")
        print("请运行: pip install windows-curses (Windows)")
        print("或: pip3 install windows-curses (Linux/macOS)")


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "--install":
        install_dependencies()
    else:
        # Just check and inform
        if sys.platform == "win32":
            try:
                import curses
            except ImportError:
                print("提示: Windows 用户首次运行请执行: pip install windows-curses")
        run_game()
