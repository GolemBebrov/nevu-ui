from __future__ import annotations
from collections.abc import Callable
from math import ceil
from typing import Unpack, overload

from nevu_ui.core.annotations import SizeLike, StyleLike
from nevu_ui.components._typehints import (
    ProgressBarKwargs,
    ProgressBarKwargsLong,
    ProgressBarKwargsShort,
    _TypedProgressBar
)
from nevu_ui.components.widgets.widget import Widget
from nevu_ui.core.enums import ParamLayer
from nevu_ui.core.state import nevu_state
from nevu_ui.cython import Vector2
from nevu_ui.cython.pygame_shapes import transform_into_rounded_rect
from nevu_ui.presentation.theme import PairColorRole

def _calculate_progress(value: float, start: float, end: float) -> float:
    span = end - start
    if span == 0:
        return 1
    return max(0, min(1, (value - start) / span))


class ProgressBar(Widget, _TypedProgressBar):
    @overload
    def __init__(
        self,
        size: SizeLike = None,
        style: StyleLike = None,
        **params: Unpack[ProgressBarKwargsLong],
    ): ...
    @overload
    def __init__(
        self,
        size: SizeLike = None,
        style: StyleLike = None,
        **params: Unpack[ProgressBarKwargsShort],
    ): ...
    def __init__(
        self,
        size: SizeLike = None,
        style: StyleLike = None,
        **params: Unpack[ProgressBarKwargs],
    ):
        super().__init__(size, style, **params)
        low = min(self.start_value, self.end_value)
        high = max(self.start_value, self.end_value)
        clamped = min(high, max(low, self.current_value))
        if clamped != self.current_value:
            self.current_value = clamped
        else:
            self._progress = _calculate_progress(clamped, self.start_value, self.end_value)
        self._bar_ready = True

    def _init_flags(self):
        super()._init_flags()
        self._bar_ready = False

    def _init_booleans(self):
        super()._init_booleans()
        self.hoverable = False
        self._pending_value_callback = True

    def _init_numerical(self):
        super()._init_numerical()
        self._progress = 0
        self._last_drawn_px = -1

    def _init_objects(self):
        super()._init_objects()
        self._cap_surface = None
        self._small_bar_surface = None
        self._cached_bar_key = None

    def _add_params(self):
        super()._add_params()
        self._param_meta_require(PairColorRole)
        self._add_param(
            "start_value",
            int | float,
            0,
            setter=self._start_value_setter,
            length=1
        )
        self._add_param_link("start", "start_value", length=-1)
        self._add_param(
            "end_value",
            int | float,
            100,
            setter=self._end_value_setter,
            length=1
        )
        self._add_param_link("end", "end_value", length=-1)
        self._add_param(
            "current_value",
            int | float,
            0,
            layer=ParamLayer.Complicated,
            setter=self._current_value_setter,
            length=1
        )
        self._add_param_link("current", "current_value", length=-1)
        self._add_param("on_current_value_change", None | Callable, None, length=1)
        self._add_param_link("on_value_change", "on_current_value_change", length=-1)
        self._add_param(
            "filled_rect_role",
            PairColorRole,
            PairColorRole.Background,
            setter=self._filled_rect_role_setter,
            length=1
        )
        self._add_param_link("role", "filled_rect_role", length=-1)

    @property
    def progress(self):
        return self._progress

    @progress.setter
    def progress(self, value):
        value = max(0, min(1, float(value)))
        self._progress = value
        self.current_value = (
            self.start_value + (self.end_value - self.start_value) * value
        )

    def _filled_rect_role_setter(self, value):
        if self._bar_ready:
            self._changed = True
            self._cached_bar_key = None
        return value

    def _start_value_setter(self, value):
        if self._bar_ready:
            self._changed = True
            self._last_drawn_px = -1
            self._progress = _calculate_progress(self.current_value, value, self.end_value)
            self._pending_value_callback = True
        return value

    def _end_value_setter(self, value):
        if self._bar_ready:
            self._changed = True
            self._last_drawn_px = -1
            self._progress = _calculate_progress(self.current_value, self.start_value, value)
            self._pending_value_callback = True
        return value

    def _current_value_setter(self, value):
        low = min(self.start_value, self.end_value)
        high = max(self.start_value, self.end_value)
        value = min(high, max(low, value))

        param = self.get_param("current_value")
        has_old = param is not None and param.value is not None
        old_value = param.value if has_old else None
        new_progress = _calculate_progress(value, self.start_value, self.end_value)

        if has_old and value == old_value and self._progress == new_progress:
            return value

        self._progress = new_progress

        if not self._bar_ready or not self.booted:
            self._changed = True
            self._pending_value_callback = True
            return value

        no_border_width = self._current_size_no_borders.x
        new_width = int(no_border_width * new_progress)
        if new_progress > 0 and new_width == 0:
            new_width = 1

        if type(self) is not ProgressBar or new_width != self._last_drawn_px:
            self._changed = True

        if self.on_current_value_change is not None and value != old_value:
            self._pending_value_callback = False
            self.on_current_value_change(self, value)

        return value

    def set_progress_by_value(self, value: float):
        span = self.end_value - self.start_value
        if span == 0:
            self.progress = 1.0
            return
        self.progress = (value - self.start_value) / span

    def _draw_start(self):
        super()._draw_start()
        if self._pending_value_callback:
            self._pending_value_callback = False
            if self.on_current_value_change is not None:
                self.on_current_value_change(self, self.current_value)

    def _resize_content(self, resize_ratio: Vector2):
        super()._resize_content(resize_ratio)
        self._last_drawn_px = -1
        self._cap_surface = None
        self._small_bar_surface = None
        self._cached_bar_key = None

    def _draw_main(self):
        super()._draw_main()
        if self._progress <= 0 or not self.surface:
            self._last_drawn_px = 0
            return

        rsize = self._current_size_no_borders
        relm = self.relm
        style = self.style
        progress = max(0.0, min(1.0, self._progress))

        width = int(rsize.x * progress)
        if progress > 0 and width == 0:
            width = 1
        height = round(rsize.y)

        if width <= 0 or height <= 0:
            self._last_drawn_px = 0
            return

        raw_br = style.border_radius[0]
        radius_px = max(0.0, relm(max(0.0, raw_br - style.border_width)))
        half_w = width * 0.5

        y_decrease = 0.0
        if half_w < radius_px:
            y_decrease = radius_px - half_w
            if height - y_decrease * 2 > 0:
                height = int(height - y_decrease * 2)

        if width <= 0 or height <= 0:
            self._last_drawn_px = 0
            return

        self._last_drawn_px = width
        bar_r = min(half_w, height * 0.5, radius_px)
        bar_x = self._current_borders_size.x
        bar_y = self._current_borders_size.y + y_decrease
        bar_color = self.renderer.core.normalize_color(
            style.get_pair_color(self.filled_rect_role)
        )

        if self._forced_context.backend.raylib:
            renderer = nevu_state.window.renderer
            assert nevu_state.window.is_raylib(renderer)
            with self.surface:
                renderer.draw_sdf_rect(
                    (bar_x, bar_y),
                    (width, height),
                    (bar_r, bar_r, bar_r, bar_r),
                    bar_color,
                    glassy=style.glassy,
                )
        else:
            bx, by = int(bar_x), int(bar_y)
            cap_half = int(ceil(bar_r)) + 1 if bar_r > 0 else 0
            native = self.surface.native

            if cap_half == 0 and bar_color[3] == 255:
                native.fill(bar_color, (bx, by, width, height))
            elif cap_half > 0 and width >= cap_half * 2 and bar_color[3] == 255:
                cap_key = (cap_half, height, bar_color, round(bar_r, 3))
                if self._cap_surface is None or self._cached_bar_key != cap_key:
                    self._cap_surface = self.renderer.core.create_surface((cap_half * 2, height))
                    transform_into_rounded_rect(self._cap_surface.native, bar_r, bar_color)
                    self._cached_bar_key = cap_key

                cap = self._cap_surface.native
                native.blit(cap, (bx, by), (0, 0, cap_half, height))
                mid_w = width - cap_half * 2
                if mid_w > 0:
                    native.fill(bar_color, (bx + cap_half, by, mid_w, height))
                native.blit(cap, (bx + width - cap_half, by), (cap_half, 0, cap_half, height))
            else:
                buf_w = max(width, int(rsize.x))
                buf_h = max(height, round(rsize.y))
                if (
                    self._small_bar_surface is None
                    or self._small_bar_surface.width < buf_w
                    or self._small_bar_surface.height < buf_h
                ):
                    self._small_bar_surface = self.renderer.core.create_surface((buf_w, buf_h))
                sub = self._small_bar_surface.native.subsurface((0, 0, width, height))
                transform_into_rounded_rect(sub, bar_r, bar_color)
                native.blit(sub, (bx, by))

    def _kill_base(self):
        self._cap_surface = None
        self._small_bar_surface = None
        self._cached_bar_key = None
        super()._kill_base()
