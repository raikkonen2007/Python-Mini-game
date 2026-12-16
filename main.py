"""Python Mini Games 실행 파일.

    python main.py
"""
import asyncio

import pygame  # noqa: F401  웹(pygbag)은 main.py의 import를 보고 필요한 패키지를 받습니다

from minigames.app import App
from minigames.scenes.menu import MenuScene


async def main():
    app = App()
    await app.run(MenuScene(app))


if __name__ == "__main__":
    asyncio.run(main())
