import contextlib
from dataclasses import dataclass
from typing import Iterator, TypeVar
from .size import _SizeRule
from nevu_ui.core.annotations import SizeLike
from nevu_ui.core.enums import Align, Backend


class ConfigType:
    class Window:
        class Size:
            Small = (600, 300)
            Medium = (800, 600)
            Big = (1600, 800)

        Display = Backend

        class Utils:
            All = ["keyboard", "mouse", "time"]
            Keyboard = ["keyboard"]
            Mouse = ["mouse"]
            Time = ["time"]

class DictAccessMixin:
    def __getitem__(self, key):
        try:
            return getattr(self, key)
        except AttributeError as e:
            raise KeyError(key) from e

    def __setitem__(self, key, value):
        setattr(self, key, value)

    def get(self, key, default=None):
        return getattr(self, key, default)

class Counter:
    __slots__ = ("val", "max_val", "ended", "_initial_val")

    def __init__(self, val: int | float, max_val: int | float | None = None):
        self.val = val
        self._initial_val = val
        self.max_val = max_val or float("inf")
        self.ended = False

    def inc(self, add: int | float = 1):
        self.val += add
        if self.max_val is not None and self.val > self.max_val:
            self.val = self.max_val
            self.ended = True

    def reset(self, reset_value: int | float | None = None):
        self.val = reset_value if reset_value is not None else self._initial_val
        self.ended = False

class GlobalsBase:
    def __init__(self):
        pass

    @property
    def library(self):
        return nevu_globals

    def modify(self, **kwargs):
        nevu_globals.update(kwargs)

    @contextlib.contextmanager
    def modify_temp(self, **kwargs):
        saved_state = {}
        added_keys = []

        for key in kwargs:
            if key in nevu_globals:
                saved_state[key] = nevu_globals[key]
            else:
                added_keys.append(key)
        self.modify(**kwargs)

        try:
            yield
        finally:
            for key in added_keys:
                if key in nevu_globals:
                    del nevu_globals[key]

            for key, old_value in saved_state.items():
                nevu_globals[key] = old_value


nevu_globals = {}

# Namespace
@dataclass
class FlexConfig:
    max_size: SizeLike | None = None
    min_size: SizeLike | None = None
    grow: float = 0
    shrink: float = 0
    align_self: Align | None = None
    basis: float | _SizeRule | None = None

class Element:
    __slots__ = ("id", "text")
    def __init__(self, text, id: str | None = None):
        self.text = text
        self.id = id


class Elements:
    @staticmethod
    def create(*items):
        final_list = []
        element_list = []
        element_pair = []
        try:
            for item in items:
                if isinstance(item, Element):
                    element_list.append(item)
                    continue
                elif not isinstance(item, str):
                    if isinstance(item, (list, tuple)) and len(item) == 2:
                        element_pair = [str(item[0]), item[1] if item[1] else None]
                    else:
                        element_pair = [str(item), None]
                else:
                    element_pair = [item, None]
                final_list.append(element_pair)
        except Exception as e:
            raise ValueError("Some objects cannot be converted into str", e) from e

        element_list.extend(Element(pair[0], pair[1]) for pair in final_list)
        return element_list

StateType = TypeVar("StateType")

class StateVariable[StateType]:
    def __init__(self, static: StateType, hover: StateType, active: StateType):
        self.static: StateType = static
        self.hover: StateType = hover
        self.active: StateType = active

    def __getitem__(self, name: str | int) -> StateType:
        if name in [0, "static"]:
            return self.static
        elif name in [1, "hover"]:
            return self.hover
        elif name in [2, "active"]:
            return self.active
        raise KeyError

    def __setitem__(self, name: int | str, value: StateType):
        if name == 0:
            self.static = value
        elif name == 1:
            self.hover = value
        elif name == 2:
            self.active = value
        elif name in {"static", "hover", "active"}:
            setattr(self, name, value)
        else:
            raise KeyError

    def __iter__(self) -> Iterator[StateType]:
        yield self.static
        yield self.hover
        yield self.active

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, StateVariable):
            return False
        return (self.static, self.hover, self.active) == (
            other.static,
            other.hover,
            other.active,
        )

    def __hash__(self) -> int:
        return hash((self.static, self.hover, self.active))
