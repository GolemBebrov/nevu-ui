from __future__ import annotations
from typing import Unpack, overload
from nevu_ui.components.layouts.grid.base import Grid
from nevu_ui.components.nevuobject import NevuObject
from nevu_ui.core.annotations import GridSingleContentLike, SizeLike, StyleLike, AnyNumber
from nevu_ui.components._typehints import (
    GridKwargs,
    GridKwargsLong,
    GridKwargsShort
)

class Column(Grid):
    @overload
    def __init__(
        self,
        content: GridSingleContentLike | None = None,
        size: SizeLike = None,
        style: StyleLike = None,
        **params: Unpack[GridKwargsLong],
    ):
        """
        WARNING: 'column' param is locked and cannot be changed in Column
        """

    @overload
    def __init__(
        self,
        content: GridSingleContentLike | None = None,
        size: SizeLike = None,
        style: StyleLike = None,
        **params: Unpack[GridKwargsShort],
    ):
        """
        WARNING: 'x' param is locked and cannot be changed in Column
        """

    def __init__(
        self,
        content: GridSingleContentLike | None = None,
        size: SizeLike = None,
        style: StyleLike = None,
        **params: Unpack[GridKwargs],
    ):
        super().__init__(content, size, style, **params)  # type: ignore

    def _add_params(self):
        super()._add_params()
        self._block_param("column")

    def add_items(self, content: GridSingleContentLike | None):  # type: ignore
        if not content:
            return
        for ycoord, item in content.items():
            self.add_item(item, ycoord)

    def kill_item_by_pos(self, y: AnyNumber):  # type: ignore
        return super().kill_item_by_pos(1, y)

    def add_item(self, item: NevuObject, y: AnyNumber):  # type: ignore
        return super().add_item(item, 1, y)

    def get_item(self, y: AnyNumber) -> NevuObject | None:  # type: ignore
        return super().get_item(1, y)
