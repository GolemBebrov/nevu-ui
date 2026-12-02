from __future__ import annotations

import weakref
from typing import Any, TypeGuard, Unpack, overload

from nevu_ui.components._templates import _AlignTemplate
from nevu_ui.components._typehints import (
    ScrollKwargs,
    ScrollKwargsLong,
    ScrollKwargsShort,
    _TypedScroll
)
from nevu_ui.components.layouts import BaseLayout
from nevu_ui.components.nevuobject import NevuObject
from nevu_ui.components.widgets import Widget
from nevu_ui.core.annotations import SizeLike, StyleLike
from nevu_ui.core.error_formats import format_nvtype_nvobject_error
from nevu_ui.core.enums import (
    Align,
    AnimType,
    Bind,
    CustomFunctions,
    HoverState,
    Orientation,
)
from nevu_ui.core.state import nevu_state
from nevu_ui.cython.logic.logic import (
    update_items,
    draw_items,
    get_absolute_coordinates,
    predraw_raylib_widgets,
)
from nevu_ui.cython.logic.logic import (
    scrollable_recollide_items,
    scrollable_update_collided,
)
from nevu_ui.cython.vector2 import Vector2
from nevu_ui.presentation.theme import SubThemeRole
from nevu_ui.presentation.style import Style
from nevu_ui.utils import keyboard, mouse
from nevu_ui.utils.keys import Keys

class ScrollBar(Widget):
    def __init__(
        self,
        size: SizeLike,
        style: Style,
        orientation: Orientation,
        **params,
    ):
        super().__init__(size, style, **params)
        self.orientation = orientation
        self._add_custom_flags(CustomFunctions.update_main)

    def _add_params(self):
        super()._add_params()
        self._change_param_default("clickable", True)
        self._change_param_default("hoverable", True)

    def _init_numerical(self):
        super()._init_numerical()
        self._percentage = 0
        self.z = 99
        self._drag_start_mouse = 0
        self._drag_start_percentage = 0

    def _init_booleans(self):
        super()._init_booleans()
        self.scrolling = False

    def _init_lists(self):
        super()._init_lists()
        self.track_start_local = Vector2(0, 0)
        self.track_length = Vector2(0, 0)

    def _system_callback_binds(self):
        super()._system_callback_binds()
        self._system_callbacks.bind(Bind.Click, _scrollbar_on_click)
        self._system_callbacks.bind(Bind.KeyUp, _scrollbar_on_keyup)
        self._system_callbacks.bind(Bind.KeyUpAbandon, _scrollbar_on_keyup_abandon)

    @property
    def percentage(self) -> float:
        return self._percentage

    @percentage.setter
    def percentage(self, value: float):
        axis = self.orientation.axis
        self._percentage = max(0.0, min(float(value), 100.0))
        movable_area = self.track_length[axis] - self.current_size[axis]
        if movable_area <= 0:
            self.coordinates[axis] = self.track_start_local[axis]
            return
        path_to_add = movable_area * (self._percentage / 100.0)
        self.coordinates[axis] = self.track_start_local[axis] + path_to_add

    def set_scroll_params(self, start_local: Vector2, length: Vector2):
        self.track_start_local = start_local
        self.track_length = length

    def _update_main(self):
        super()._update_main()
        axis = self.orientation.axis
        if self.scrolling:
            movable_area = self.track_length[axis] - self.current_size[axis]
            if movable_area > 0:
                mouse_delta = mouse.pos[axis] - self._drag_start_mouse
                perc_delta = (mouse_delta / movable_area) * 100.0
                self.percentage = self._drag_start_percentage + perc_delta

    def move_by_percents(self, percents: float):
        self.percentage = self.percentage + percents
        self.scrolling = False

    def set_percents(self, percents: float):
        self.percentage = percents
        self.scrolling = False


class Scroll(BaseLayout, _TypedScroll):
    content_type = list[tuple[Align, NevuObject] | NevuObject]
    @overload
    def __init__(
        self,
        content: content_type | None = None,
        size: SizeLike = None,
        style: StyleLike = None,
        **params: Unpack[ScrollKwargsLong],
    ): ...
    @overload
    def __init__(
        self,
        content: content_type | None = None,
        size: SizeLike = None,
        style: StyleLike = None,
        **params: Unpack[ScrollKwargsShort],
    ): ...
    def __init__(
        self,
        content: content_type | None = None,
        size: SizeLike = None,
        style: StyleLike = None,
        **params: Unpack[ScrollKwargs],
    ):
        super().__init__(content, size, style, **params)

    def _create_template(  # type: ignore
        self, size: SizeLike, content: content_type | None,
    ):
        return _AlignTemplate(size, content)  # type: ignore

    def _init_booleans(self):
        super()._init_booleans()
        self._scroll_needs_update = False

    def _init_numerical(self):
        super()._init_numerical()
        self.actual_max_main = 0

    def _init_lists(self):
        super()._init_lists()
        self.widgets_alignment = []
        self.collided_items = []
        self._offset = Vector2()
        self._last_known_abs_coords = Vector2(-9999, -9999)
        self._last_window_size = Vector2(-9999, -9999)

    def _coordinates_setter(self, coordinates: Vector2) -> bool:
        if self.booted is False:
            return True
        self.cached_coordinates = None
        self._update_scroll_bar()
        self._update_offset()
        return True

    def _add_params(self):
        super()._add_params()
        self._param_meta_require(Align, Vector2, Orientation)
        self._add_param("key_power", int | float, 5)
        self._add_param("scroll_power", int | float, 5)
        self._add_param("inverted_scrolling", bool, False)
        self._add_param("scrollbar_relative_size", Vector2 | type(None), None)
        self._add_param("basic_alignment", Align | type(None), None)
        self._add_param("append_key", Any, Keys.A)
        self._add_param("descend_key", Any, Keys.D)
        self._add_param("spacing", int | float, 30, layer=1)
        self._add_param("orientation", Orientation, Orientation.Column)

    def _system_callback_binds(self):
        super()._system_callback_binds()
        self._system_callbacks.bind(Bind.Scroll, _scroll_on_scroll)
        self._system_callbacks.bind(Bind.ItemKill, _scroll_on_item_kill, add_to_end=False)
        self._system_callbacks.bind(Bind.ItemAdd, _scroll_on_item_add)

    def _lazy_init(self, content: content_type | None = None, size: Vector2 | list | None = None):  # type: ignore
        super()._lazy_init(size, content)  # type: ignore
        self._init_scroll_bar()
        self._update_scroll_bar()

    def add_items(self, content: content_type | None):
        if not content: return
        for content_item in content:
            if isinstance(content_item, tuple):
                align, item = content_item
            elif isinstance(content_item, NevuObject):
                align, item = self.basic_alignment, content_item
            else:
                raise TypeError(format_nvtype_nvobject_error("list[tuple[Align, NevuObject] or NevuObject]", "content", f"{content}.\nWrong part: {content_item}", self))
            assert type(align) is Align and isinstance(item, NevuObject), (
                f"Incorrect align or item ({align}, {item})"
            )
            self.add_item(item, align)

    def _init_scroll_bar(self):
        self.scroll_bar = self._create_scroll_bar()
        self._boot_scrollbar(self.scroll_bar)

    def _boot_up(self):
        super()._boot_up()
        self._regenerate_coordinates()

    def _boot_scrollbar(self, scroll_bar: ScrollBar):
        scroll_bar._boot_up()
        scroll_bar._init_start()
        scroll_bar.booted = True

    def get_offset(self) -> int | float:
        return self.actual_max_main / 100 * self.scroll_bar.percentage

    def _widget_drawable(self, item: NevuObject):
        rect1 = item.get_rect()
        rect2 = self.get_rect()
        return rect1.collide_rect(rect2)

    def _raylib_predraw(self):
        need_recollide = (
            self.absolute_coordinates.x != self._last_known_abs_coords.x
            or self.absolute_coordinates.y != self._last_known_abs_coords.y
        )
        if need_recollide:
            self.collided_items = scrollable_recollide_items(self, self.items)
            self._last_known_abs_coords.x = self.absolute_coordinates.x
            self._last_known_abs_coords.y = self.absolute_coordinates.y

        predraw_raylib_widgets(self.collided_items, BaseLayout, Widget)
        if self.floating_items:
            predraw_raylib_widgets(self.floating_items, BaseLayout, Widget)

        if self.actual_max_main > 0 and self.scroll_bar._changed:
            self.scroll_bar.draw()

    @staticmethod
    def _is_scrollable(layout: NevuObject) -> TypeGuard["Scroll"]:
        return isinstance(layout, Scroll)

    def _draw_main(self):
        draw_items(self, self.collided_items, BaseLayout, Widget)
        if self.actual_max_main > 0:
            draw_items(self, [self.scroll_bar], BaseLayout, Widget)

    def _update_main(self):
        super()._update_main()
        assert self.scroll_bar
        scroll_bar = self.scroll_bar

        if self._context.menu and self._context.menu._window:
            win_size = self._context.menu._window.size
            if (
                win_size.x != self._last_window_size.x
                or win_size.y != self._last_window_size.y
            ):
                self._last_window_size = Vector2.from_xy(win_size.x, win_size.y)
                self._regenerate_max_values()
                self._update_scroll_bar()
                self._scroll_needs_update = True

        if self.actual_max_main > 0:
            old_percentage = scroll_bar.percentage
            scroll_bar.update()
            if old_percentage != scroll_bar.percentage:
                self._scroll_needs_update = True
            if not scroll_bar.visible:
                scroll_bar.turn_on()
        else:
            if scroll_bar.visible:
                scroll_bar.turn_off()
        has_animating_items = any(
            item.animation_manager and item.animation_manager.get(AnimType.Position) is not None
            for item in self.items
        )
        if self._scroll_needs_update or has_animating_items:
            self._update_offset()
            update_items(
                self.items,
                self.cached_coordinates or [],
                self._context.menu.absolute_coordinates,
                self._offset,
                self,
                True,
            )
            self.collided_items = scrollable_recollide_items(self, self.items)
            if self.actual_max_main > 0:
                coords = self._get_scrollbar_coordinates()
                if coords:
                    scroll_bar.coordinates = coords
                    scroll_bar.absolute_coordinates = get_absolute_coordinates(self, scroll_bar)
            self._scroll_needs_update = False
        scrollable_update_collided(self.collided_items)

    def _get_align_offset(self, item: NevuObject, alignment: Align) -> float:
        cross_axis = self.orientation.cross_axis
        size_diff = self.current_size[cross_axis] - item.current_size[cross_axis]

        match alignment:
            case Align.CENTER:
                offset = size_diff * 0.5
            case Align.RIGHT | Align.BOTTOM:
                offset = size_diff
            case _:
                offset = 0.0

        return offset

    def _regenerate_coordinates(self):
        super()._regenerate_coordinates()
        self._regenerate_max_values()
        spacing = self.spacing
        main_axis = self.orientation.axis
        cross_axis = self.orientation.cross_axis
        main_ratio = self._resize_ratio[main_axis]
        spacing = self.spacing * main_ratio

        items = self.items
        widgets_alignment = self.widgets_alignment

        cached_coordinates = []
        current_main = spacing

        for item, align in zip(items, widgets_alignment):
            new_coords = Vector2()
            new_coords[main_axis] = self.coordinates[main_axis] + current_main + (spacing * 0.5)
            new_coords[cross_axis] = self.coordinates[cross_axis] + self._get_align_offset(item, align)
            item.set_coordinates(new_coords)
            item.absolute_coordinates = get_absolute_coordinates(self, item)
            current_main += item.current_size[main_axis] + spacing

            cached_coordinates.append(item.coordinates.copy())

        self.cached_coordinates = cached_coordinates
        self._update_offset()

        update_items(
            items,
            self.cached_coordinates or [],
            self._context.menu.absolute_coordinates,
            self._offset,
            self,
            False
        )
        self.collided_items = scrollable_recollide_items(self, self.items)
        if hasattr(self, "scroll_bar") and self.scroll_bar:
            self._update_scroll_bar()
            coords = self._get_scrollbar_coordinates()
            self.scroll_bar.coordinates = coords
            self.scroll_bar.absolute_coordinates = get_absolute_coordinates(self, self.scroll_bar)

    def _update_start(self):
        super()._update_start()
        if self.hover_state == HoverState.NotHovered: return
        if nevu_state.keyboard_focused: return
        assert self.scroll_bar
        inverse = -1 if self.inverted_scrolling else 1
        fdown = keyboard.is_fdown
        if fdown(self.append_key):
            scroll_bar = self.scroll_bar
            scroll_bar._percentage += self.key_power * -inverse
            scroll_bar._percentage = max(0, min(100, scroll_bar._percentage))
            self._scroll_needs_update = True
        if fdown(self.descend_key):
            scroll_bar = self.scroll_bar
            scroll_bar._percentage += self.key_power * inverse
            scroll_bar._percentage = max(0, min(100, scroll_bar._percentage))
            self._scroll_needs_update = True

    def _update_scroll_bar(self):
        if not self._context or not self._context.menu: return
        assert self._context.menu._window
        main_axis = self.orientation.axis
        cross_axis = self.orientation.cross_axis

        local_coords = self.coordinates
        local_start = Vector2.from_xy(0, 0)
        assert self.scroll_bar
        local_start[cross_axis] = (local_coords + self.current_size - self.scroll_bar.current_size)[cross_axis]
        local_start[main_axis] = local_coords[main_axis]
        track_length = Vector2.from_xy(0, 0)
        track_length[main_axis] = self.current_size[main_axis]
        self.scroll_bar.set_scroll_params(local_start, track_length)

    def _resize_content(self, resize_ratio: Vector2):
        assert self.scroll_bar
        old_percentage = self.scroll_bar.percentage
        super()._resize_content(resize_ratio)
        self.scroll_bar._resize(resize_ratio)
        self._update_scroll_bar()
        self.scroll_bar.set_percents(old_percentage)
        self.cached_coordinates = None
        self._scroll_needs_update = True
        self._regenerate_coordinates()
        self.scroll_bar.scrolling = False
        self._update_offset()
        assert self._context.menu
        update_items(
            self.items,
            self.cached_coordinates or [],
            self._context.menu.absolute_coordinates,
            self._offset,
            self,
            False
        )

    def turn_off(self, *, recursive=True):
        super().turn_off(recursive=recursive)
        if recursive and hasattr(self, "scroll_bar") and self.scroll_bar:
            self.scroll_bar.turn_off()

    def turn_on(self, *, recursive=True):
        super().turn_on(recursive=recursive)
        if recursive and hasattr(self, "scroll_bar") and self.scroll_bar:
            self.scroll_bar.turn_on()

    def add_item(self, item: NevuObject, alignment: Align | None = None):  # type: ignore
        alignment = alignment or self.basic_alignment or Align.CENTER
        self.widgets_alignment.append(alignment)
        try:
            super().add_item(item)
        except Exception:
            self.widgets_alignment.pop()
            raise

    def clear(self):
        for item in list(self.items):
            item.kill()
        self.items.clear()
        self.widgets_alignment.clear()
        self.collided_items.clear()
        self.cached_coordinates = None
        self._offset = Vector2()
        if hasattr(self, "scroll_bar") and self.scroll_bar:
            self.scroll_bar._percentage = 0.0
        self._scroll_needs_update = True
        self._restart_coordinates()

    def set_items_style(self, style: Style):
        super().set_items_style(style)
        self.apply_scroll_bar_style(style)

    def apply_scroll_bar_style(self, style: Style):
        assert self.scroll_bar is not None
        self.scroll_bar.style = style

    def _restart_coordinates(self):
        self.actual_max_main = 0

    def _create_scroll_bar(self) -> ScrollBar:
        if not self.scrollbar_relative_size:
            percentage = Vector2.from_xy(0, 0)
            percentage[self.orientation.axis] = 4
            percentage[self.orientation.cross_axis] = 2
        else:
            percentage = self.scrollbar_relative_size
        size = self.size / 100 * percentage
        bar = ScrollBar(size, self.style(), self.orientation)
        self._connect(bar)
        return bar

    def _connect_to_ctx(self, ctx):
        super()._connect_to_ctx(ctx)
        if self.scroll_bar:
            self.scroll_bar._connect_to_ctx(ctx)

    def _kill_base(self):
        super()._kill_base()
        if hasattr(self, "scroll_bar") and self.scroll_bar:
            self.scroll_bar.kill()
            del self.scroll_bar
            self.scroll_bar = None

    def _get_scrollbar_coordinates(self) -> Vector2:
        main_axis = self.orientation.axis
        cross_axis = self.orientation.cross_axis
        main_ratio = self._resize_ratio[main_axis]
        coordinates = self.coordinates
        size = self.size
        scroll_bar = self.scroll_bar
        assert scroll_bar
        res = Vector2.from_xy(0, 0)
        res[cross_axis] = coordinates[cross_axis] + self.rel(size - scroll_bar.size)[cross_axis]
        res[main_axis] = coordinates[main_axis] + main_ratio * (size[main_axis] - scroll_bar.size[main_axis]) / 100.0 * scroll_bar.percentage
        return res

    def _update_offset(self):
        main_axis = self.orientation.axis
        main_ratio = self._resize_ratio[main_axis]
        offset = Vector2.from_xy(0, 0)
        offset[main_axis] = main_ratio * self.get_offset()
        self._offset = offset

    def _regenerate_max_values(self):
        assert nevu_state.window, "Window is not initialized"
        main_axis = self.orientation.axis
        main_ratio = self._resize_ratio[main_axis]
        if main_ratio <= 0:
            self.actual_max_main = 0
            return
        spacing = self.spacing * main_ratio
        total_height = spacing

        for item in self.items:
            total_height += item.current_size[main_axis] + spacing

        visible_height = self.current_size[main_axis]

        self.actual_max_main = max(
            0, (total_height - visible_height) / main_ratio
        )

    def _scroll_pass_condition(self):
        return False

class VScroll(Scroll):
    def _add_params(self):
        super()._add_params()
        self._change_param_default("append_key", Keys.Up)
        self._change_param_default("descend_key", Keys.Down)
        self._change_param_default("basic_alignment", Align.LEFT)
        self._change_param_default("orientation", Orientation.Column)
        self._block_param("orientation")

class HScroll(Scroll):
    def _add_params(self):
        super()._add_params()
        self._change_param_default("append_key", Keys.Left)
        self._change_param_default("descend_key", Keys.Right)
        self._change_param_default("basic_alignment", Align.TOP)
        self._change_param_default("orientation", Orientation.Row)
        self._block_param("orientation")

# === NOT CLASS FUNCTIONS ===
def _scrollbar_on_click(self: ScrollBar):
    self.scrolling = True
    main_axis = self.orientation.axis
    self._drag_start_mouse = mouse.pos[main_axis]
    self._drag_start_percentage = self._percentage

def _scrollbar_on_keyup(self: ScrollBar):
    self.scrolling = False

def _scrollbar_on_keyup_abandon(self: ScrollBar):
    self.scrolling = False

def _scroll_on_scroll(self: Scroll, side: bool):
    direction = 1 if side else -1
    if self.inverted_scrolling:
        direction *= -1

    assert self.scroll_bar

    old_percentage = self.scroll_bar._percentage
    self.scroll_bar._percentage += self.scroll_power * direction
    self.scroll_bar._percentage = max(0, min(100, self.scroll_bar._percentage))

    if self.scroll_bar._percentage == old_percentage:
        if self._parent is not None:
            self._parent._notify(Bind.Scroll, side)
        return

    self._scroll_needs_update = True

def _scroll_on_item_kill(self: Scroll, item):
    self.mark_dirty()
    if item in self.items:
        idx = self.items.index(item)
        if idx < len(self.widgets_alignment):
            self.widgets_alignment.pop(idx)
    if item in self.collided_items:
        self.collided_items.remove(item)

def _scroll_on_item_add(self: Scroll, item):
    if self.booted: self._update_scroll_bar()
