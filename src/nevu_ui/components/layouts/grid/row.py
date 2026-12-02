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

class Row(Grid):
    @overload
    def __init__(
        self,
        content: GridSingleContentLike | None = None,
        size: SizeLike = None,
        style: StyleLike = None,
        **params: Unpack[GridKwargsLong],
    ):
        """
        WARNING: 'row' param cannot be changed in Row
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
        WARNING: 'y' param cannot be changed in Row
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
        self._block_param("row")

    def add_items(self, content: GridSingleContentLike | None):  # type: ignore
        if not content:
            return
        for xcoord, item in content.items():
            self.add_item(item, xcoord)

    def kill_item_by_pos(self, x: AnyNumber):  # type: ignore
        return super().kill_item_by_pos(x, 1)

    def add_item(self, item: NevuObject, x: AnyNumber):  # type: ignore
        return super().add_item(item, x, 1)

    def get_item(self, x: AnyNumber) -> NevuObject | None:  # type: ignore
        return super().get_item(x, 1)
