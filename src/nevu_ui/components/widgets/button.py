from __future__ import annotations
import copy
from collections.abc import Callable
from typing import Unpack, overload

from nevu_ui.components._typehints import (
    ButtonKwargs,
    ButtonKwargsLong,
    ButtonKwargsShort,
    _TypedButton
)
from nevu_ui.components.widgets.label import Label
from nevu_ui.core.annotations import SizeLike, StyleLike
from nevu_ui.core.enums import Bind

class Button(Label, _TypedButton):
    @overload
    def __init__(
        self,
        function: Callable,
        text: str,
        size: SizeLike = None,
        style: StyleLike = None,
        **params: Unpack[ButtonKwargsLong],
    ): ...
    @overload
    def __init__(
        self,
        function: Callable,
        text: str,
        size: SizeLike = None,
        style: StyleLike = None,
        **params: Unpack[ButtonKwargsShort],
    ): ...
    def __init__(
        self,
        function: Callable,
        text: str,
        size: SizeLike = None,
        style: StyleLike = None,
        **params: Unpack[ButtonKwargs],
    ):
        super().__init__(text, size, style, **params)
        self.function = function

    def _system_callback_binds(self):
        super()._system_callback_binds()
        self._system_callbacks.bind(Bind.KeyUp, _button_on_keyup)

    def _add_params(self):
        super()._add_params()
        self._add_param("is_active", bool, True)
        self._add_param("throw_errors", bool, False)
        self._change_param_default("hoverable", True)
        self._change_param_default("clickable", True)

    def _create_clone(self):
        return self.__class__(
            self.function,
            self._template["text"],
            self._template["size"],
            copy.deepcopy(self.style),
            **self.kwargs,
        )

# === NOT CLASS FUNCTIONS ===

def _button_on_keyup(self: Button):
    if not ((func := self.function) and self.is_active):
        return
    try:
        func()
    except Exception as e:
        if self.throw_errors:
            raise e
        else:
            print(
                f"Error in Button(id = {self.id}, text = {self.text!r}) function: {e}"
            )

__all__ = ["Button"]
