import functools

import nevu_ui.core.modules as md
from nevu_ui.core.enums import Backend
from nevu_ui.cython.raylib.raylib import is_key_down, is_key_pressed, is_key_up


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


class PygameKeyboard:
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


class RaylibKeyboard:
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


def set_keyboard(backend: Backend):
    global keyboard
    if not isinstance(keyboard, UnselectedKeyboard):
        keyboard = UnselectedKeyboard()
    keyboard.select(backend)


class UnselectedKeyboard(_BaseKeyboard):
    def __init__(self): ...

    def select(self, backend: Backend):
        match backend:
            case Backend.Pygame:
                self.__class__ = PygameKeyboard  # type: ignore
            case Backend.RayLib:
                self.__class__ = RaylibKeyboard  # type: ignore
        self.__init__()


keyboard: _BaseKeyboard = UnselectedKeyboard()  # type: ignore
