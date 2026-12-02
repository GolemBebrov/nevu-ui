from __future__ import annotations
from typing import Unpack

from nevu_ui.components._typehints import WidgetKwargs
from nevu_ui.components.widgets.widget import Widget
from nevu_ui.core.annotations import SizeLike
from nevu_ui.presentation import color
from nevu_ui.presentation.style import Style


class EmptyWidget(Widget):
    def __init__(self, size: SizeLike = None, **params: Unpack[WidgetKwargs]):
        super().__init__(size, Style(), **params)

    def draw(self):
        if not self._visible or self._wait_mode or self._dead or not self.surface:
            return
        self._changed = False
        self.surface.clear(color.Blank)

    def _create_clone(self):
        return self.__class__(self._template["size"], **self.kwargs)
