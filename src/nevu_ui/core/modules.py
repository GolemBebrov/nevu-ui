from __future__ import annotations
from nevu_ui.core.enums import Backend
from typing import TYPE_CHECKING
if TYPE_CHECKING:
    from nevu_ui.window import Window

rl = None
pygame = None

def init_modules(window: Window):
    global rl, pygame
    backend = window.backend
    if backend == Backend.RayLib:
        try:
            import pyray
            rl = pyray
        except ImportError:
            raise ImportError(
                "Raylib is not installed, raylib backend is not available."
                "try `pip install raylib`"
            )
    if backend == Backend.Pygame:
        try:
            import pygame
            if not hasattr(pygame, "IS_CE"):
                raise ImportError
        except ImportError:
            raise ImportError(
                "Pygame-CE is not installed, pygame backend is not available.\n"
                "If you have legacy pygame installed, try:\n"
                "  1. `pip uninstall pygame`(not ce)\n"
                "  2. `pip install pygame-ce`"
            )
