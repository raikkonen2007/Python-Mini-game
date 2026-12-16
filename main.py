"""Python Mini Games 실행 파일.

    python main.py
"""
import asyncio

from minigames.app import App
from minigames.scenes.menu import MenuScene


async def main():
    app = App()
    await app.run(MenuScene(app))


if __name__ == "__main__":
    asyncio.run(main())
