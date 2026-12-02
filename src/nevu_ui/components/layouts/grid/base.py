from __future__ import annotations
from typing import Unpack, overload
from nevu_ui.components.layouts import BaseLayout
from nevu_ui.components._typehints import (
    GridKwargs,
    GridKwargsLong,
    GridKwargsShort,
    _TypedGrid
)
from nevu_ui.components.nevuobject import NevuObject
from nevu_ui.components.widgets import Widget
from nevu_ui.core.annotations import AnyNumber, SizeLike, StyleLike, GridContentLike
from nevu_ui.core.enums import Bind
from nevu_ui.core.size import _SizeRule
from nevu_ui.core.size.rules import Cgc, Cgch, Cgcw, Gc, Gch, Gcw
from nevu_ui.cython.logic.logic import (
    update_items,
    draw_items,
    get_absolute_coordinates,
)
from nevu_ui.cython.vector2 import Vector2

_still_offset = Vector2()

class Grid(BaseLayout, _TypedGrid):
    @overload
    def __init__(
        self,
        content: GridContentLike | None = None,
        size: SizeLike = None,
        style: StyleLike = None,
        **params: Unpack[GridKwargsLong],
    ): ...
    @overload
    def __init__(
        self,
        content: GridContentLike | None = None,
        size: SizeLike = None,
        style: StyleLike = None,
        **params: Unpack[GridKwargsShort],
    ): ...
    def __init__(
        self,
        content: GridContentLike | None = None,
        size: SizeLike = None,
        style: StyleLike = None,
        **params: Unpack[GridKwargs],
    ):
        super().__init__(content, size, style, **params)  # type: ignore

    def _add_params(self):
        super()._add_params()
        self._add_param("column", int | float, 1, length=1)
        self._add_param("row", int | float, 1, length=1)
        self._add_param_link("y", "row", length=-1)
        self._add_param_link("x", "column", length=-1)

    def _init_lists(self):
        super()._init_lists()
        self.grid_coordinates: list[Vector2] = []

    def _lazy_init(self, size: Vector2 | list, content: GridContentLike | None = None):  # type: ignore
        super()._lazy_init(size)
        self.cell_height = self.size[1] / self.row
        self.cell_width = self.size[0] / self.column

    def _system_callback_binds(self):
        super()._system_callback_binds()
        self._system_callbacks.bind(Bind.ItemKill, _grid_on_item_kill, add_to_end=False)

    def add_items(self, content: GridContentLike | None):
        if not content:
            return
        for coords, item in content.items():
            self.add_item(item, coords[0], coords[1])

    def _regenerate_coordinates(self):
        super()._regenerate_coordinates()
        if not self.booted: return
        self.cached_coordinates = []
        cell_size = Vector2.from_xy(
            self._current_size_no_borders.x / self.column,
            self._current_size_no_borders.y / self.row,
        )
        coords_margin = self.coordinates + self._current_borders_size
        for item, grid_pos in zip(self.items, self.grid_coordinates):
            current_cell_size = grid_pos * cell_size
            size_adapt_vec = (cell_size - item.get_actual_size()) / 2
            coordinates = coords_margin + current_cell_size + size_adapt_vec
            item.set_coordinates(coordinates)
            item.absolute_coordinates = get_absolute_coordinates(self, item)
            self.cached_coordinates.append(coordinates.xy)

    def _update_main(self):
        items = self.items
        cached_coordinates = self.cached_coordinates
        menu = self._context.menu
        if not items or not cached_coordinates or not menu:
            return
        update_items(items, cached_coordinates, menu.absolute_coordinates, _still_offset, self, False)

    def _parse_gcx(self, grid_cell_rule: _SizeRule, grid_cell_type: type[_SizeRule], pos: int):  # type: ignore
        if self._context.menu is None:
            raise self._unconnected_layout_error("Gcx coords")
        if self._context.menu._window is None:
            raise self._uninitialized_layout_error("Gcx coords")
        coord_type = type(grid_cell_rule)
        if coord_type is Gc:
            return self._percent_helper(
                (self.cell_width, self.cell_height)[pos], grid_cell_rule.value
            )
        elif coord_type is Gcw:
            return self._percent_helper((self.cell_width), grid_cell_rule.value)
        elif coord_type is Gch:
            return self._percent_helper((self.cell_height), grid_cell_rule.value)
        elif coord_type is Cgc:
            return self._percent_helper(
                self.rel(Vector2(self.cell_width, self.cell_height))[pos], grid_cell_rule.value
            )
        elif coord_type is Cgcw:
            return self._percent_helper(self.relx(self.cell_width), grid_cell_rule.value)
        elif coord_type is Cgch:
            return self._percent_helper(self.rely(self.cell_height), grid_cell_rule.value)

    def add_item(self, item: NevuObject, x: AnyNumber, y: AnyNumber):  # type: ignore
        if x > self.column or y > self.row or x < 1 or y < 1:
            raise ValueError(
                f"Grid index out of range: x={x}, y={y}."
                f"Grid size is {self.column}x{self.row}."
                "Note: Grid index starts from 1."
            )
        added_coords = Vector2.from_xy(x - 1, y - 1)
        for coordinates in self.grid_coordinates:
            if coordinates == added_coords:
                raise ValueError(f"Grid slot at {x}x{y} already used.")
        self.grid_coordinates.append(added_coords)
        try:
            super().add_item(item)
        except Exception:
            self.grid_coordinates.pop()
            raise

    def _draw_main(self):
        draw_items(self, self.items, BaseLayout, Widget)

    def get_column(self, x: AnyNumber) -> list[NevuObject]:
        items = zip(self.items, self.grid_coordinates)
        return [item for item, coords in items if coords.x == x - 1]

    def get_row(self, y: AnyNumber) -> list[NevuObject]:
        items = zip(self.items, self.grid_coordinates)
        return [item for item, coords in items if coords.y == y - 1]

    def kill_item_by_pos(self, x: AnyNumber, y: AnyNumber) -> None:
        widget = self.get_item(x, y)
        if widget:
            self.kill_item(widget)

    def get_item_grid(self, item: NevuObject) -> Vector2 | None:
        for grid_item, coords in zip(self.items, self.grid_coordinates):
            if grid_item == item:
                return coords

    def get_item(self, x: AnyNumber, y: AnyNumber) -> NevuObject | None:
        for item, coords in zip(self.items, self.grid_coordinates):
            if coords.x == x - 1 and coords.y == y - 1:
                return item

#NOT CLASS FUNCTIONS
def _grid_on_item_kill(self: Grid, item):
    if item in self.items:
        idx = self.items.index(item)
        self.items.pop(idx)
        self.grid_coordinates.pop(idx)
