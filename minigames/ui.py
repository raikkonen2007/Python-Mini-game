"""글꼴과 글자 그리기 도우미."""
from __future__ import annotations

import pygame

from .config import BLACK

_cache: dict[int, pygame.font.Font] = {}


def font(size: int) -> pygame.font.Font:
    if size not in _cache:
        _cache[size] = pygame.font.Font(None, size)
    return _cache[size]


def text(surf, msg, size, color, center=None, topleft=None, topright=None, shadow=True):
    """그림자를 넣은 글자를 그립니다."""
    f = font(size)
    img = f.render(msg, True, color)
    rect = img.get_rect()
    if center:
        rect.center = center
    elif topright:
        rect.topright = topright
    else:
        rect.topleft = topleft or (0, 0)
    if shadow:
        surf.blit(f.render(msg, True, BLACK), rect.move(2, 2))
    surf.blit(img, rect)
    return rect


def dim(surf, alpha=150):
    """화면을 어둡게 덮습니다 (일시정지·게임 오버 배경)."""
    shade = pygame.Surface(surf.get_size(), pygame.SRCALPHA)
    shade.fill((0, 0, 0, alpha))
    surf.blit(shade, (0, 0))
