import functools

import nevu_ui.core.modules as md
from nevu_ui.core.enums import Backend
from nevu_ui.cython.raylib.raylib import is_key_down, is_key_pressed, is_key_up
from typing import TYPE_CHECKING

class _BaseKeyboard:
    def update(self): ...
    def is_fdown(self, key: int) -> bool: ...
    def is_down(self, key: int) -> bool: ...
    def is_up(self, key: int) -> bool: ...

def _keyboard_initialised_only(func):
    @functools.wraps(func)
    def wrapper(self, *args, **kwargs):
        return False if self._keys_now is None else func(self, *args, **kwargs)

    return wrapper


class PygameKeyboard(_BaseKeyboard):
    def __init__(self):
        self._keys_now = None
        self._keys_prev = None

    def update(self) -> None:
        if self._keys_now is None:
            self._keys_now = md.pygame.key.get_pressed()
            self._keys_prev = self._keys_now
            return
        self._keys_prev = self._keys_now
        self._keys_now = md.pygame.key.get_pressed()

    @_keyboard_initialised_only
    def is_fdown(self, key: int) -> bool:
        assert self._keys_now is not None and self._keys_prev is not None
        return self._keys_now[key] and not self._keys_prev[key]

    @_keyboard_initialised_only
    def is_down(self, key: int) -> bool:
        assert self._keys_now is not None and self._keys_prev is not None
        return self._keys_now[key]

    @_keyboard_initialised_only
    def is_up(self, key: int) -> bool:
        assert self._keys_now is not None and self._keys_prev is not None
        return not self._keys_now[key] and self._keys_prev[key]


class RaylibKeyboard(_BaseKeyboard):
    def __init__(self): ...
    def update(self): ...

    def is_fdown(self, key: int):
        """USE RAYLIB OR NEVU UI KEYS"""
        return is_key_pressed(key)

    def is_down(self, key: int):
        """USE RAYLIB OR NEVU UI KEYS"""
        return is_key_down(key)

    def is_up(self, key: int):
        """USE RAYLIB OR NEVU UI KEYS"""
        return is_key_up(key)

class _KeyboardProxyImpl:
    __slots__ = ("_backend_keyboard",)
    def __init__(self) -> None:
        self._backend_keyboard: _BaseKeyboard | None = None

    def select(self, backend: Backend) -> None:
        match backend:
            case Backend.Pygame:
                self._backend_keyboard = PygameKeyboard()
            case Backend.RayLib:
                self._backend_keyboard = RaylibKeyboard()

    def _get_initialized_error(self):
        return RuntimeError("Keyboard backend was not initialized! Call select() first.")

    def update(self) -> None:
        if self._backend_keyboard is None:
            raise self._get_initialized_error()
        self._backend_keyboard.update()

    def __getattr__(self, name: str):
        if self._backend_keyboard is None:
            raise self._get_initialized_error()
        return getattr(self._backend_keyboard, name)

    def __setattr__(self, name: str, value) -> None:
        if name == "_backend_keyboard":
            object.__setattr__(self, name, value)
            return
        if self._backend_keyboard is None:
            raise self._get_initialized_error()
        setattr(self._backend_keyboard, name, value)

if TYPE_CHECKING:
    class _KeyboardProxy(_BaseKeyboard):
        def select(self, backend: Backend) -> None: ...
    keyboard: _KeyboardProxy
else:
    keyboard = _KeyboardProxyImpl()
