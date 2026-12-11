from __future__ import annotations

import copy
from collections.abc import Iterator
from itertools import chain
from typing import Any, TypeGuard, Unpack, overload

from nevu_ui.core.annotations import SizeLike, StyleLike
from nevu_ui.components._templates import _LayoutTemplate
from nevu_ui.components.nevuobject import NevuObject
from nevu_ui.components.widgets import Widget
from nevu_ui.core.error_formats import format_nevuobject_type_error
from nevu_ui.core.enums import Bind, CustomFunctions, ParamLayer
from nevu_ui.core.size.rules import (
    Auto,
    CFill,
    CFillH,
    CFillW,
    Cvh,
    Cvw,
    Fill,
    FillH,
    FillW,
    Vh,
    Vw,
    _all_gcx,
    _SizeRule,
)
from nevu_ui.cython.logic.logic import (
    draw_floating_items,
    predraw_raylib_widgets,
)
from nevu_ui.components._typehints import (
    BaseLayoutKwargs,
    BaseLayoutKwargsLong,
    BaseLayoutKwargsShort,
    _TypedBaseLayout
)
from nevu_ui.cython.vector2 import Vector2
from nevu_ui.presentation.style import Style
from nevu_ui.presentation._style_typed import _StyleParams


class BaseLayout(NevuObject, _TypedBaseLayout):
    items: list[NevuObject]
    floating_items: list[NevuObject]
    content_type = list
    @overload
    def __init__(
        self,
        content: Any = None,
        size: SizeLike = None,
        style: StyleLike = None,
        **params: Unpack[BaseLayoutKwargsLong],
    ): ...
    @overload
    def __init__(
        self,
        content: Any = None,
        size: SizeLike = None,
        style: StyleLike = None,
        **params: Unpack[BaseLayoutKwargsShort],
    ): ...
    def __init__(
        self,
        content: Any = None,
        size: SizeLike = None,
        style: StyleLike = None,
        **params: Unpack[BaseLayoutKwargs],
    ):
        super().__init__(size, style, **params)
        self._set_node_type(1)
        self.add_items(content)
        self._template = self._create_template(content = content, size = self._template.size)


    def _all_items(self) -> Iterator[NevuObject]:
        return chain(self.items, self.floating_items)

    def _unconnected_layout_error(self, item):
        return ValueError(f"Cant use {item} in unconnected layout {self}")

    def _uninitialized_layout_error(self, item):
        return ValueError(f"Cant use {item} in uninitialized layout {self}")

    def _raylib_predraw(self):
        if self.items:
            predraw_raylib_widgets(self.items, BaseLayout, Widget)
        if self.floating_items:
            predraw_raylib_widgets(self.floating_items, BaseLayout, Widget)
        self._draw_canvas()

    def _boot_up(self):
        self.booted = True
        for item in self._all_items():
            assert isinstance(item, (Widget, BaseLayout))
            self._connect(item)
            self._normalize_item_size(item)
            self._start_item(item)
            item.booted = True
            item._boot_up()

    def __getitem__(self, id: str) -> NevuObject:
        return self.get_item_by_id_strict(id)

    def _create_template(self, content: Any, size: Any):  # type: ignore
        return _LayoutTemplate(content = content, size = size)

    def _init_lists(self):
        super()._init_lists()
        self.floating_items = []
        self.items = []
        self._size_rule_parsers = {self._parse_vx, self._parse_fillx, self._parse_gcx, self._parse_auto}
        self.cached_coordinates = None

    def _init_booleans(self):
        super()._init_booleans()
        self._can_be_main_layout = True
        self._locked = False
        self._add_custom_flags(
            CustomFunctions.update_start |
            CustomFunctions.draw_start |
            CustomFunctions.draw_main |
            CustomFunctions.update_main |
            CustomFunctions.draw_end
        )

    def _lazy_init(self, size: Vector2 | list, content: content_type | None = None):
        super()._lazy_init(size)

    def _system_callback_binds(self):
        super()._system_callback_binds()
        self._system_callbacks.bind(Bind.ItemAdd, _layout_on_item_add)
        self._system_callbacks.bind(Bind.ItemSizeChange, _layout_on_item_size)
        self._system_callbacks.bind(Bind.ItemKill, _layout_on_item_kill)
        self._system_callbacks.bind(Bind.SelfAdded, _layout_on_self_added)

    def _add_params(self):
        super()._add_params()
        self._param_meta_require(Widget)
        self._add_param("bg_widget", Widget | type(None), None, layer = ParamLayer.Lazy, setter = self._bg_widget_setter)

    def _bg_widget_setter(self, value) -> Widget | None:
        if self.bg_widget:
            self.kill_item(self.bg_widget)
        if value is None: return
        assert isinstance(value, Widget), "bg_widget must be widget"
        value._template.size = self.size.xy
        value.set_coordinates(Vector2.from_xy(0, 0))
        value = self.add_floating_item(value)
        value.size = self.size.xy
        value.z = -999
        self._connect(value)
        assert self.floating_items[-1] is value, f"{self.floating_items[-1], value}"
        return value

    def add_items(self, content: Any):
        if content is None: return
        raise NotImplementedError(f"{self.__class__.__name__} do NOT support declarative content addition")

    def _coordinates_setter(self, coordinates: Vector2) -> bool:
        if self.coordinates.x != coordinates.x or self.coordinates.y != coordinates.y:
            delta = coordinates - self.coordinates
            if self.cached_coordinates is not None:
                for i, item in enumerate(self.items):
                    if i < len(self.cached_coordinates):
                        self.cached_coordinates[i] += delta
                    if isinstance(item, BaseLayout):
                        item.set_coordinates(item.coordinates + delta)
                    else:
                        item.coordinates += delta
                    item.absolute_coordinates += delta
            else:
                self.cached_coordinates = None
        return True

    @staticmethod
    def _percent_helper(size, value):
        return size / 100 * value

    def _parse_vx(self, viewport_rule: _SizeRule, viewport_type: type[_SizeRule], pos: int) -> float | None:
        if self._context.menu is None:
            raise self._unconnected_layout_error("Vx like coords")
        if self._context.menu._window is None:
            raise self._uninitialized_layout_error("Vx like coords")
        if viewport_type is Cvw:
            return self._percent_helper(self._context.menu._window.size.x, viewport_rule.value)
        elif viewport_type is Cvh:
            return self._percent_helper(self._context.menu._window.size.y, viewport_rule.value)
        elif viewport_type is Vw:
            return self._percent_helper(self._context.menu._window.original_size.x, viewport_rule.value)
        elif viewport_type is Vh:
            return self._percent_helper(self._context.menu._window.original_size.y, viewport_rule.value)

    def _parse_fillx(self, fill_rule: _SizeRule, fill_type: type[_SizeRule], pos: int) -> float | None:
        if self._context.menu is None:
            raise self._unconnected_layout_error("FillX coords")
        if self._context.menu._window is None:
            raise self._uninitialized_layout_error("FillX coords")
        if fill_type is Fill:
            return self._percent_helper(self.original_size[pos], fill_rule.value)
        elif fill_type is FillW:
            return self._percent_helper(self.original_size.x, fill_rule.value)
        elif fill_type is FillH:
            return self._percent_helper(self.original_size.y, fill_rule.value)
        elif fill_type is CFill:
            return self._percent_helper(self._current_size_no_borders[pos], fill_rule.value)
        elif fill_type is CFillW:
            return self._percent_helper(self._current_size_no_borders.x, fill_rule.value)
        elif fill_type is CFillH:
            return self._percent_helper(self._current_size_no_borders.y, fill_rule.value)

    def _parse_gcx(self, grid_cell_rule: _SizeRule, grid_cell_type: type[_SizeRule], pos: int):
        if grid_cell_type in _all_gcx:
            raise ValueError(
                f"Handling for SizeRule '{grid_cell_type.__name__}' is only Grid feature"
            )

    def _parse_auto(self, auto_rule: _SizeRule, auto_type: type[_SizeRule], pos: int):
        if auto_type is Auto:
            return auto_rule


    def _size_rule_to_number(self, size_rule, pos: int = 0) -> float:
        if not isinstance(size_rule, _SizeRule):
            return size_rule
        result = None
        rule_type = type(size_rule)
        for parser in self._size_rule_parsers:
            result = parser(size_rule, rule_type, pos)
            if result is not None:
                return result

        raise ValueError(f"Handling for SizeRule '{rule_type.__name__}' is not implemented")

    def _normalize(self, size):
        x, y = copy.deepcopy(size)
        has_auto = type(x) is Auto or type(y) is Auto
        if type(x) is not Auto:
            x = self._size_rule_to_number(x, 0)
        if type(y) is not Auto:
            y = self._size_rule_to_number(y, 1)
        if has_auto:
            return (x, y)
        return Vector2.from_xy(x, y)

    def _normalize_item_size(self, item: NevuObject):
        if self.booted is False: return
        item_size = item._template.size
        assert item_size is not None, f"in {self} with {self.id}: {item} with {item.id} has no size"
        item._template["size"] = self._normalize(item_size)

    def _start_item(self, item: NevuObject):
        if self.booted is False: return

        item._wait_mode = False
        item.start_pos = self._normalize(item.start_pos)
        item._init_start()

    def _resize_content(self, resize_ratio: Vector2):
        super()._resize_content(resize_ratio)
        self.cached_coordinates = None
        self._border_font_surface = None
        for item in self._all_items():
            assert isinstance(item, (Widget, BaseLayout))
            item._resize(self._resize_ratio)

    @staticmethod
    def is_layout(item: Any) -> TypeGuard[BaseLayout]:
        return isinstance(item, BaseLayout)

    @staticmethod
    def is_widget(item: Any) -> TypeGuard[Widget]:
        return isinstance(item, Widget)

    def _item_add(self, item: NevuObject):
        if self._locked:
            raise RuntimeError(f"{self.__class__.__name__} with {self.get_param("id")} is locked.")
        if not isinstance(item, NevuObject):
            raise TypeError(
                format_nevuobject_type_error(
                    "NevuObject",
                    "item",
                    item,
                    self,
                    "BaseLayout.add_item/add_floating_item",
                )
            )
        if not item.single_instance:
            item = item.clone()
        self._connect(item)
        self._normalize_item_size(item)
        self._start_item(item)
        if self.booted:
            item.booted = True
            item._boot_up()
            item._resize(self._resize_ratio)
        return item

    def add_item(self, item: NevuObject):
        item = self._item_add(item)
        self._notify(Bind.BeforeItemAdd, item)
        self.items.append(item)
        self._notify(Bind.ItemAdd, item)
        item._notify(Bind.SelfAdded, self)
        return item

    def add_floating_item(self, item: NevuObject):
        item = self._item_add(item)
        self._notify(Bind.BeforeItemAdd, item)
        self.floating_items.append(item)
        self._notify(Bind.ItemAdd, item)
        item._notify(Bind.SelfAdded, self)
        return item

    def lock(self):
        self._locked = True

    def unlock(self):
        self._locked = False

    def set_items_style(self, style: Style):
        for item in self._all_items():
            assert isinstance(item, (Widget, BaseLayout))
            if self.is_widget(item):
                item.style = style
                item.cache.clear()
            elif self.is_layout(item):
                item.set_items_style(style)

        if self.bg_widget:
            self.bg_widget.style = style
            self.bg_widget.cache.clear()

    def set_items_style_patch(self, **patch: Unpack[_StyleParams]):
        for item in self._all_items():
            assert isinstance(item, (Widget, BaseLayout))
            if self.is_widget(item):
                item.style = item.style(**patch)
                item.cache.clear()
            elif self.is_layout(item):
                item.set_items_style_patch(**patch)

    def _draw_start(self):
        draw_floating_items(self, self.floating_items, BaseLayout, Widget)

    def _update_start(self):
        for item in self.floating_items:
            assert self._context.menu, self._unconnected_layout_error(item)
            item.absolute_coordinates = (
                self.absolute_coordinates + self.rel(item.coordinates)
            )
            item.update()

        if self.cached_coordinates is None and self.booted:
            self._regenerate_coordinates()

    def _regenerate_coordinates(self):
        for item in self._all_items():
            if not item._wait_mode:
                continue
            self._normalize_item_size(item)
            self._start_item(item)

    def get_item_by_id(self, id: str) -> NevuObject | None:
        if id is None:
            return None
        return next((item for item in self._all_items() if item.id == id), None)

    def get_item_by_id_strict(self, id: str) -> NevuObject:
        if id is None:
            raise ValueError("ID cannot be None")
        if result := next((item for item in self._all_items() if item.id == id), None):
            return result
        else:
            raise ValueError(f"Item with id {id} not found")

    def _create_clone(self):
        return self.__class__(
            copy.deepcopy(self._template["content"]),
            self._template["size"],
            copy.deepcopy(self.style),
            **self.kwargs,
        )

    def get_item_list_pos(self, item: NevuObject) -> int:
        if item in self.items:
            return self.items.index(item)
        elif item in self.floating_items:
            return self.floating_items.index(item)
        else:
            return -1

    def is_item_floating(self, item: NevuObject) -> bool:
        return item in self.floating_items

    def kill_item_by_id(self, id: str):
        item = self.get_item_by_id(id)
        if item:
            self.kill_item(item)

    def kill_item(self, item: NevuObject):
        item.kill()

    def _kill_base(self):
        super()._kill_base()
        self._size_rule_parsers.clear()
        for item in list(self._all_items()):
            item.kill()
        if self._template.content:
            content = self._template.content
            if isinstance(content, dict):
                for item in content.values():
                    item.kill()
            elif isinstance(content, list):
                for item in content:
                    if isinstance(item, tuple):
                        item[-1].kill()
        self.items.clear()
        self.floating_items.clear()
        self.kwargs = {}

    def turn_off(self, *, recursive=True):
        super().turn_off(recursive=recursive)
        if recursive:
            for item in self._all_items():
                item.turn_off(recursive=recursive)

    def turn_on(self, *, recursive=True):
        super().turn_on(recursive=recursive)
        if recursive:
            for item in self._all_items():
                item.turn_on(recursive=recursive)

    def _set_inner_active(self, value: bool):
        super()._set_inner_active(value)
        for item in self._all_items():
            item._set_inner_active(value)

    def mark_dirty(self):
        self.cached_coordinates = None

    def show(self, *, recursive=True):
        super().show()
        for item in self._all_items():
            item.show()

    def hide(self, *, recursive=True):
        super().hide()
        for item in self._all_items():
            item.hide()

#NOT CLASS FUNCTIONS
def _layout_on_item_add(self: BaseLayout, item):
    self.mark_dirty()

def _layout_on_item_size(self: BaseLayout, item):
    self.mark_dirty()

def _layout_on_item_kill(self: BaseLayout, item):
    self.mark_dirty()
    if item in self.items:
        self.items.remove(item)
    elif item in self.floating_items:
        self.floating_items.remove(item)

def _layout_on_self_added(self: BaseLayout, parent):
    self.cached_coordinates = None
    self._regenerate_coordinates()
