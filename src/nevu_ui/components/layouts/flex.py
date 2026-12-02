from __future__ import annotations
import copy
from typing import Unpack, overload

from nevu_ui.components.layouts.base import BaseLayout
from nevu_ui.components._typehints import (
    FlexKwargs,
    FlexKwargsLong,
    FlexKwargsShort,
    _TypedFlex
)
from nevu_ui.components.nevuobject import NevuObject
from nevu_ui.components.widgets import Widget
from nevu_ui.core.enums import (
    Align,
    Bind,
    CacheType,
    CustomFunctions,
    FlexJustify,
    Orientation,
)
from nevu_ui.core.size.rules import (
    Auto,
    CFill,
    CFillH,
    CFillW,
    Fill,
    FillH,
    FillW,
    Px,
    _all_fillx,
    _all_gcx,
    _all_vx,
    _SizeRule,
)
from nevu_ui.cython.logic.logic import (
    update_items,
    draw_items,
    get_absolute_coordinates,
)
from nevu_ui.cython.vector2 import Vector2


_still_offset = Vector2()
MAIN_LEN_STR = "main_len"
SEC_LEN_STR = "sec_len"
ITEMS_STR = "items"
BASES_STR = "bases"
BASE_STR = "base"
GROW_STR = "grow"
SHRINK_STR = "shrink"
ALIGN_STR = "align"
MIN_MAIN_STR = "min_main"
MAX_MAIN_STR = "max_main"
MIN_SEC_STR = "min_sec"
MAX_SEC_STR = "max_sec"

FLEX_EPS = 0.01

class Flex(BaseLayout, _TypedFlex):
    _supports_global_size = False
    content_type = list[NevuObject]
    @overload
    def __init__(
        self,
        *content,
        style=None,
        **params: Unpack[FlexKwargsLong],
    ): ...
    @overload
    def __init__(
        self,
        *content,
        style=None,
        **params: Unpack[FlexKwargsShort],
    ): ...
    def __init__(
        self,
        *content,
        style=None,
        **params: Unpack[FlexKwargs],
    ):
        super().__init__(content, size = Vector2(), style = style, **params)

    def _init_booleans(self):
        super()._init_booleans()
        self._is_recalculating = False
        self._add_custom_flags(
            CustomFunctions.draw_main |
            CustomFunctions.update_main
        )

    def _init_lists(self):
        super()._init_lists()
        self._base_sizes: dict[NevuObject, Vector2] = {}
        self._applied_sizes: dict[NevuObject, Vector2] = {}

    def _init_objects(self):
        super()._init_objects()
        self._forced_size: Vector2 | None = None

    def _add_params(self):
        super()._add_params()
        self._param_meta_require(FlexJustify, Orientation, Align, Vector2)
        self._add_param("orientation", Orientation, Orientation.Row, setter=self._dirty_setter)
        self._add_param("wrap", bool, True, setter=self._dirty_setter)
        self._add_param("justify_content", FlexJustify, FlexJustify.Start, setter=self._dirty_setter)
        self._add_param("align_items", Align, Align.CENTER, setter=self._dirty_setter)
        self._add_param("gap", int | float | Vector2, 10, setter=self._dirty_setter)
        self._add_param("max_wrap_size", int | float, 0, setter=self._dirty_setter)

    def _system_callback_binds(self):
        super()._system_callback_binds()
        self._system_callbacks.bind(Bind.ItemKill, _flex_on_item_kill)

    def _dirty_setter(self, value):
        self.mark_dirty()
        return value

    def add_items(self, content):
        for item in content:
            if not isinstance(item, NevuObject):
                raise TypeError(f"Flex content must be NevuObject, got {type(item)}")
            self.add_item(item)

    def _item_add(self, item: NevuObject):
        item = super()._item_add(item)
        if self.booted:
            item._resize(Vector2.from_xy(1, 1))
            if isinstance(item, BaseLayout):
                item._regenerate_coordinates()
        return item

    def _resize_content(self, resize_ratio: Vector2):
        super()._resize_content(Vector2.from_xy(1, 1))
        self._regenerate_coordinates()

    def _get_item_base_size(self, item: NevuObject) -> Vector2:
        if getattr(item, "_auto_sized", False):
            base = item.original_size.xy
            self._base_sizes[item] = base.xy
            return base

        last_applied = self._applied_sizes.get(item)
        if last_applied is None or item.size != last_applied:
            self._base_sizes[item] = item.size.xy

        return self._base_sizes[item].xy

    def _get_gap(self) -> Vector2:
        gap = self.gap
        if isinstance(gap, int | float):
            return Vector2.from_xy(gap, gap)
        return gap

    def _get_available_space(self, axis: int | None = None) -> float:
        main_axis = axis if axis is not None else self.orientation.axis
        if self._forced_size is not None and self._forced_size[main_axis] > 0:
            return float(self._forced_size[main_axis])
        if self.max_wrap_size > 0 and main_axis == self.orientation.axis:
            return float(self.max_wrap_size)

        if self._parent is not None and getattr(self._parent, "_supports_global_size", True):
            main_side_size = self._parent.current_size[main_axis]
            if main_side_size > 0:
                return float(main_side_size)

        return float("inf")

    def _flex_parse_fillx(self, fill_type: type[_SizeRule], axis: int | None = None) -> float | None:
        if fill_type is FillH or fill_type is CFillH:
            return self._get_available_space(1)
        if fill_type is FillW or fill_type is CFillW:
            return self._get_available_space(0)
        if fill_type == Fill or fill_type is CFill:
            return self._get_available_space(axis)

    def _resolve_flex_rule(self, rule, axis: int | None = None) -> float | None:
        if rule is None:
            return None
        if not isinstance(rule, _SizeRule):
            return float(rule)
        if isinstance(rule, Px):
            return float(rule.value)
        if isinstance(rule, Auto):
            return None
        rule_type = type(rule)
        if rule_type in _all_vx:
            return self._parse_vx(rule, rule_type, axis or 0)
        if rule_type in _all_fillx:
            result = self._flex_parse_fillx(rule_type, axis)
            if result is None or result == float("inf"):
                return None
            return self._percent_helper(result, rule.value)

        if rule_type in _all_gcx:
            raise ValueError(
                f"Handling for SizeRule '{rule_type.__name__}' is only Grid feature"
            )
        raise ValueError(f"Handling for SizeRule '{rule_type.__name__}' is not implemented")

    def _resolve_config_size(self, size, axis: int | None = None) -> tuple[float | None, float | None]:
        if size is None:
            return None, None
        if isinstance(size, int | float):
            return float(size), float(size)
        main_axis = self.orientation.axis
        axis = axis if axis is not None else main_axis
        cross_axis = self.orientation.cross_axis
        main = self._resolve_flex_rule(size[main_axis], axis)
        sec = self._resolve_flex_rule(size[cross_axis], (axis + 1) % 2)
        return main, sec

    def _collect_flex_data(self, axis: int | None = None):
        flex_data = {}
        main_axis = axis if axis is not None else self.orientation.axis
        sec_axis = (main_axis + 1) % 2
        for item in self.items:
            config = item.flex_config
            if config is None:
                continue
            grow = max(0, float(config.grow))
            shrink = max(0, float(config.shrink))
            align_self = config.align_self
            basis = self._resolve_flex_rule(config.basis, main_axis) if config.basis is not None else None
            min_main, min_sec = self._resolve_config_size(config.min_size, main_axis)
            max_main, max_sec = self._resolve_config_size(config.max_size, main_axis)
            if (
                not grow and not shrink
                and align_self is None and basis is None
                and min_main is None and min_sec is None
                and max_main is None and max_sec is None
            ):
                continue
            base = self._get_item_base_size(item)
            if basis is not None:
                base[main_axis] = basis
            if min_main is not None and base[main_axis] < min_main:
                base[main_axis] = min_main
            if max_main is not None and base[main_axis] > max_main:
                base[main_axis] = max_main
            if min_sec is not None and base[sec_axis] < min_sec:
                base[sec_axis] = min_sec
            if max_sec is not None and base[sec_axis] > max_sec:
                base[sec_axis] = max_sec
            flex_data[item] = {
                BASE_STR: base,
                GROW_STR: grow,
                SHRINK_STR: shrink,
                ALIGN_STR: align_self,
                MIN_MAIN_STR: min_main,
                MAX_MAIN_STR: max_main,
                MIN_SEC_STR: min_sec,
                MAX_SEC_STR: max_sec,
            }
        return flex_data

    def _create_line_dicts(self, axis: int, main_gap: float, flex_data: dict, available_space: float):
        wrap = self.wrap

        main_axis = self.orientation.axis
        cross_axis = self.orientation.cross_axis

        lines = []
        curr_line = []
        curr_bases = []
        curr_size = Vector2()

        def next_line():
            nonlocal curr_line, curr_bases
            if not curr_line: return
            lines.append({
                ITEMS_STR: curr_line,
                BASES_STR: curr_bases,
                MAIN_LEN_STR: curr_size[main_axis] - main_gap,
                SEC_LEN_STR: curr_size[cross_axis],
            })
            curr_line = []
            curr_bases = []
            curr_size.x = 0
            curr_size.y = 0

        items = self.items
        for item in items:
            data = flex_data.get(item)
            item_size = data[BASE_STR] if data is not None else self._get_item_base_size(item)
            if axis == 0:
                main_len = item_size.x
                cross_len = item_size.y
            else:
                main_len = item_size.y
                cross_len = item_size.x

            if wrap and curr_line and curr_size[main_axis] + main_len > available_space:
                next_line()

            curr_line.append(item)
            curr_bases.append(item_size)
            curr_size[main_axis] += main_len + main_gap
            curr_size[cross_axis] = max(cross_len, curr_size[cross_axis])

        next_line()
        return lines

    def _distribute_grow(self, bases, datas, free_space: float, axis: int | None = None):
        if free_space <= FLEX_EPS: return
        main_axis = axis if axis is not None else self.orientation.axis

        active = []
        total_grow = 0
        for i, data in enumerate(datas):
            if data is None: continue
            grow = data[GROW_STR]
            if grow <= 0: continue
            base_vec = bases[i]
            base_val = base_vec[main_axis]
            total_grow += grow
            active.append((base_vec, base_val, grow, data[MAX_MAIN_STR]))

        while active and free_space > FLEX_EPS:
            if total_grow <= 0: return
            unit = free_space / total_grow
            next_active = []
            next_total_grow = 0
            for item in active:
                base_vec, base_val, grow, limit = item
                if limit is not None and base_val + unit * grow > limit + FLEX_EPS:
                    free_space -= limit - base_val
                    base_vec[main_axis] = limit
                else:
                    next_active.append(item)
                    next_total_grow += grow

            if len(next_active) == len(active):
                for base_vec, base_val, grow, _ in active:
                    base_vec[main_axis] = base_val + unit * grow
                return

            active = next_active
            total_grow = next_total_grow

    def _distribute_shrink(self, bases, datas, overflow: float, axis: int | None = None):
        if overflow <= FLEX_EPS: return
        main_axis = axis if axis is not None else self.orientation.axis

        active = []
        weighted = 0
        for i, data in enumerate(datas):
            if data is None: continue
            shrink = data[SHRINK_STR]
            if shrink <= 0: continue
            base_vec = bases[i]
            base_val = base_vec[main_axis]
            min_main = data[MIN_MAIN_STR]
            floor = min_main if min_main is not None else 0
            weight = shrink * base_val
            weighted += weight
            active.append((base_vec, base_val, shrink, weight, floor))

        while active and overflow > FLEX_EPS:
            if weighted <= 0: return
            unit = overflow / weighted
            next_active = []
            next_weighted = 0
            for item in active:
                base_vec, base_val, shrink, weight, floor = item
                if base_val * (1 - unit * shrink) < floor - FLEX_EPS:
                    overflow -= base_val - floor
                    base_vec[main_axis] = floor
                else:
                    next_active.append(item)
                    next_weighted += weight

            if len(next_active) == len(active):
                for base_vec, base_val, shrink, _, _ in active:
                    base_vec[main_axis] = base_val * (1 - unit * shrink)
                return

            active = next_active
            weighted = next_weighted

    def _resolve_flex_sizes(self, lines, flex_data: dict, available_space: float, main_gap: float, axis: int | None = None):
        main_axis = axis if axis is not None else self.orientation.axis
        sec_axis = (main_axis + 1) % 2
        align = self.align_items

        if self._forced_size is not None and len(lines) == 1:
            lines[0][SEC_LEN_STR] = max(lines[0][SEC_LEN_STR], self._forced_size[sec_axis])

        for line in lines:
            items = line[ITEMS_STR]
            bases = line[BASES_STR]
            datas = [flex_data.get(item) for item in items]

            if available_space != float("inf"):
                free_space = available_space - line[MAIN_LEN_STR]
                if free_space > FLEX_EPS and any(data is not None and data[GROW_STR] > 0 for data in datas):
                    self._distribute_grow(bases, datas, free_space, axis)
                elif free_space < -FLEX_EPS and any(data is not None and data[SHRINK_STR] > 0 for data in datas):
                    self._distribute_shrink(bases, datas, -free_space, axis)

            sec_len = line[SEC_LEN_STR]
            for base, data in zip(bases, datas):
                data_available = data is not None
                item_align = data[ALIGN_STR] if data_available and data[ALIGN_STR] is not None else align
                if item_align != Align.STRETCH:
                    continue
                target = sec_len
                if data_available:
                    if data[MIN_SEC_STR] is not None and target < data[MIN_SEC_STR]:
                        target = data[MIN_SEC_STR]
                    if data[MAX_SEC_STR] is not None and target > data[MAX_SEC_STR]:
                        target = data[MAX_SEC_STR]
                base[sec_axis] = target

            line[MAIN_LEN_STR] = sum(base[main_axis] for base in bases) + (len(items) - 1) * main_gap

    def _apply_flex_sizes(self, lines):
        any_changed = False
        for line in lines:
            for item, base in zip(line[ITEMS_STR], line[BASES_STR]):
                self._applied_sizes[item] = base.xy
                if item.size == base: continue
                any_changed = True
                item.size = base.xy
                item.cache.clear_single(CacheType.CurrentSize)
                if not isinstance(item, Widget): continue
                item._normalize_borderradius()
                item.clear_surfaces()
                item._regen_surface()
                item._changed = True
        if any_changed and self._context is not None and self._context.window is not None:
            self._context.window.z_system.mark_dirty()

    def _get_justify_main_pos(
        self,
        justify: FlexJustify,
        total_main_len: float,
        main_len: float,
        main_gap: float,
        n_items: int,
        bases: list[Vector2],
    ):
        spacing = main_gap
        axis = self.orientation.axis

        match justify:
            case FlexJustify.Start: start_main_pos = 0
            case FlexJustify.Center:
                start_main_pos = (total_main_len - main_len) / 2
            case FlexJustify.End:
                start_main_pos = total_main_len - main_len
            case FlexJustify.SpaceBetween:
                items_sum = sum(b[axis] for b in bases)
                if n_items > 1:
                    spacing = (total_main_len - items_sum) / (n_items - 1)
                start_main_pos = 0
            case FlexJustify.SpaceAround:
                if not n_items: return 0, spacing
                items_sum = sum(b[axis] for b in bases)
                free_space = total_main_len - items_sum
                unit = free_space / n_items
                spacing = unit
                start_main_pos = unit / 2
            case FlexJustify.SpaceEvenly:
                if not n_items: return 0, spacing
                items_sum = sum(b[axis] for b in bases)
                free_space = total_main_len - items_sum
                unit = free_space / (n_items + 1)
                spacing = unit
                start_main_pos = unit
            case _:
                raise ValueError("Unknown flex justify content")

        return start_main_pos, spacing

    def _regenerate_coordinates(self):
        if self._is_recalculating: return
        super()._regenerate_coordinates()
        self._is_recalculating = True
        for item in self.items:
            item._notify(Bind.ParentRegen)
            if isinstance(item, BaseLayout) and not item._supports_global_size:
                if isinstance(item, Flex):
                    item._forced_size = None
                item._regenerate_coordinates()
                self._base_sizes[item] = item.size.xy
                self._applied_sizes.pop(item, None)

        axis = self.orientation.axis
        cross_axis = self.orientation.cross_axis

        gap_size = self._get_gap()
        main_gap = gap_size[axis]
        cross_gap = gap_size[cross_axis]

        available_space = self._get_available_space(axis)
        flex_data = self._collect_flex_data(axis)

        lines = self._create_line_dicts(axis, main_gap, flex_data, available_space)
        self._resolve_flex_sizes(lines, flex_data, available_space, main_gap, axis)

        total_size = Vector2()
        total_size[axis] = max((line[MAIN_LEN_STR] for line in lines), default=0)
        total_size[cross_axis] = sum(line[SEC_LEN_STR] for line in lines) + (len(lines) - 1) * cross_gap if lines else 0

        old_size = self.size.xy
        self.size = self._forced_size.xy if self._forced_size is not None else total_size.xy

        self.cache.clear_single(CacheType.CurrentSize)

        self._apply_flex_sizes(lines)

        cached_coordinates = []
        current_sec_pos = 0
        self_coordinates = self.coordinates
        total_main_len = self.size[axis]
        justify = self.justify_content
        align = self.align_items

        for line in lines:
            sec_len = line[SEC_LEN_STR]
            items: list[NevuObject] = line[ITEMS_STR]
            bases = line[BASES_STR]

            current_main_pos, spacing = self._get_justify_main_pos(justify, total_main_len, line[MAIN_LEN_STR], main_gap, len(items), bases)

            for item, base in zip(items, bases):
                data = flex_data.get(item)
                item_align = data[ALIGN_STR] if data is not None and data[ALIGN_STR] is not None else align
                item_sec = base[cross_axis]
                sec_offset = 0

                if item_align == Align.CENTER:
                    sec_offset = (sec_len - item_sec) / 2
                elif item_align in (Align.BOTTOM, Align.RIGHT):
                    sec_offset = sec_len - item_sec

                new_coords = self_coordinates.xy
                new_coords[axis] += current_main_pos
                new_coords[cross_axis] += current_sec_pos + sec_offset
                item.set_coordinates(new_coords)
                if isinstance(item, BaseLayout):
                    if isinstance(item, Flex):
                        natural = self._base_sizes.get(item)
                        if natural is not None and base != natural:
                            item._forced_size = base.xy
                            item._regenerate_coordinates()
                    elif item._supports_global_size:
                        item._regenerate_coordinates()

                item.absolute_coordinates = get_absolute_coordinates(self, item)
                cached_coordinates.append(item.coordinates.xy)

                current_main_pos += base[axis] + spacing

            current_sec_pos += sec_len + cross_gap

        self.cached_coordinates = cached_coordinates

        size_changed = (abs(old_size.x - self.size.x) > 0.5 or abs(old_size.y - self.size.y) > 0.5)

        if self.bg_widget and (
            size_changed
            or abs(self.bg_widget.size.x - self.size.x) > 0.5
            or abs(self.bg_widget.size.y - self.size.y) > 0.5
        ):
            self.bg_widget.size = self.size.xy
            self.bg_widget._regen_surface()
            self.bg_widget._changed = True
            self.bg_widget.clear_all()

        parent = self._parent
        if size_changed and parent:
            parent._notify(Bind.ItemSizeChange, self)

        self._is_recalculating = False

    def _update_main(self):
            if not self.items or not self.cached_coordinates or not self._context.menu:
                return
            update_items(
                self.items,
                self.cached_coordinates,
                self._context.menu.absolute_coordinates,
                _still_offset,
                self,
                False,
            )

    def _draw_main(self):
        draw_items(self, self.items, BaseLayout, Widget)

    def _create_clone(self):
        return self.__class__(
            *copy.deepcopy(self._template["content"]),
            style = copy.deepcopy(self.style),
            **self.kwargs,
        )

class VFlex(Flex):
    def _add_params(self):
        super()._add_params()
        self._change_param_default("orientation", Orientation.Vertical)
        self._block_param("orientation")

class HFlex(Flex):
    def _add_params(self):
        super()._add_params()
        self._change_param_default("orientation", Orientation.Horizontal)
        self._block_param("orientation")

__all__ = ["Flex", "VFlex", "HFlex"]

# NOT CLASS FUNCTIONS
def _flex_on_item_kill(self: Flex, item):
    self._base_sizes.pop(item, None)
    self._applied_sizes.pop(item, None)
