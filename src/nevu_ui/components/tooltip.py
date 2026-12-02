from __future__ import annotations

import copy
import weakref
from typing import TYPE_CHECKING, final

from nevu_ui.core.classes import Counter
from nevu_ui.cython import Cache, Rect, Vector2
from nevu_ui.cython.surface.surface import Surface
from nevu_ui.presentation.animations import Vector2Animation
from nevu_ui.presentation.animations.manager import AnimationManager
from nevu_ui.presentation.animations.presets import smootherstep
from nevu_ui.presentation.style import Style
from nevu_ui.core.annotations import Vec2LikeEx

if TYPE_CHECKING:
    from nevu_ui.components.nevuobject import NevuObject
from nevu_ui.core.enums import (
    Bind,
    CacheType,
    HoverState,
    RenderReturnType,
)
from nevu_ui.overlay import overlay
from nevu_ui.presentation.theme import SubThemeRole, TupleColorRole
from nevu_ui.rendering.base_renderer import BaseRenderer, DrawBaseCall, DrawTextCall
from nevu_ui.utils import mouse, time

# include <brain.h>
# include <not bugs.h>
# include <stability.h>
# define GurrenLagann

class _Tooltip:
    __slots__ = (
        "cache",
        "initial_ratio",
        "pos",
        "ratio",
        "size",
        "style",
        "title",
    )

    def __init__(self, ratio: Vector2, title: str, style: Style | None = None):
        self.initial_ratio = ratio
        self.title = title
        self.style = copy.deepcopy(style) if style is not None else Style()

        self.ratio = Vector2.from_xy(1, 1)
        self.pos = Vector2()
        self.size = Vector2()
        self.cache = Cache()

    def get_surf(self, renderer: BaseRenderer):
        return self.cache.get_or_exec(CacheType.Surface, lambda: self._render(renderer))

    def resize(self, ratio: Vector2):
        self.ratio = ratio
        self.cache.clear()

    def _render(self, renderer: BaseRenderer) -> Surface:
        current_size = self.current_size
        title_rect = Rect(0, 0, *current_size)

        surf = renderer.run_base(
            DrawBaseCall(
                size=current_size,
                style=self.style,
                color=self.style.colortheme.get_subtheme(SubThemeRole.Tertiary).on_container,
                return_type=RenderReturnType.CreateNew,
            )
        )

        title_kwargs = renderer.run_text(
            DrawTextCall(
                size=current_size,
                style=self.style,
                text=self.title,
                font_size=self.style.font_size,
                color=self.style.colortheme.get_tuple(TupleColorRole.InversePrimary),
                return_type=RenderReturnType.CreateNew,
                max_size=current_size,
            )
        )

        _, title_surf = title_kwargs

        title_width = title_surf.width
        title_rect[0] += current_size.x / 2 - title_width / 2

        assert surf
        surf.blit(title_surf, title_rect.get_int_tuple())

        return surf

    @property
    def current_size(self):
        return self.size * self.ratio


class _TooltipEx(_Tooltip):
    __slots__ = ("content",)

    def __init__(self, ratio: Vector2, title: str, content, style: Style | None = None):
        super().__init__(ratio, title, style)
        self.content = content

    def _render(self, renderer: BaseRenderer) -> Surface:
        current_size = self.current_size
        surf = renderer.run_base(
            DrawBaseCall(
                size=current_size,
                style=self.style,
                color=self.style.colortheme.get_subtheme(
                    SubThemeRole.Tertiary
                ).on_container,
                return_type=RenderReturnType.CreateNew,
                relm=(self.ratio.x + self.ratio.y) / 2
            )
        )

        title_size = current_size - Vector2.from_xy(0, current_size.y / 1.3)
        content_size = current_size - Vector2.from_xy(0, title_size.y)
        title_rect = Rect(0, 0, *title_size)
        content_rect = Rect(0, title_rect.h, *content_size)

        title_kwargs = renderer.run_text(
            DrawTextCall(
                size = current_size,
                style=self.style,
                text=self.title,
                color=self.style.colortheme.get_tuple(TupleColorRole.InversePrimary),
                return_type=RenderReturnType.CreateNew,
                max_size=title_size,
                relm=(self.ratio.x + self.ratio.y) / 2
            )
        )

        content_kwargs = renderer.run_text(
            DrawTextCall(
                size=self.current_size,
                style=self.style,
                text=self.content,
                color=self.style.colortheme.get_tuple(TupleColorRole.InversePrimary),
                return_type=RenderReturnType.CreateNew,
                max_size=content_size,
                relm=(self.ratio.x + self.ratio.y) / 2
            )
        )

        _, title_surf = title_kwargs
        _, content_surf = content_kwargs

        title_width = title_surf.width
        content_width = content_surf.width
        title_rect[0] += title_size.x / 2 - title_width / 2
        content_rect[0] += content_size.x / 2 - content_width / 2

        assert surf
        surf.blit(title_surf, (title_rect.x, title_rect.y))
        surf.blit(content_surf, (content_rect.x, content_rect.y))
        return surf

# faputa solo sosu
@final
class Tooltip:
    def __init__(self, title: str, content: str | None = None, ratio: Vec2LikeEx = None, style: Style | None = None):
        self._style = style
        self.master: NevuObject | None = None
        self._title = title
        self._content = content
        self._ratio = ratio
        if content is None:
            self._data = _Tooltip(Vector2(ratio) or Vector2(0.4, 0.2), title, style)
        else:
            self._data = _TooltipEx(Vector2(ratio) or Vector2(0.6, 0.4), title, content, style)

        self.get_surf = self._data.get_surf

        counter_max = 1.0
        self._counter = Counter(0, counter_max)
        self._counter_opened = Counter(0, counter_max * 0.1)
        self._old_coord: Vector2 = Vector2()
        self._prev_mouse_pos: Vector2 = Vector2()
        self._anim_manager = None
        self._turned_on = False

    @property
    def size(self):
        return self._data.size

    @size.setter
    def size(self, size: Vector2):
        self._data.size = size

    def resize(self, resize_ratio: Vector2):
        self._data.resize(resize_ratio)

    def _off(self, *args):
        if overlay.has_element(self):
            overlay.remove_element(self)
        self._anim_manager = None
        self._old_coord = Vector2()
        self._turned_on = False

    def _on(self, *args):
        assert self.master and self.master.renderer, ("Tooltip is not connected to NevuObject!")
        overlay.change_element(
            self,
            self.get_surf(self.master.renderer),
            self._old_coord,
            2,
            strict=False,
        )
        self._prev_mouse_pos = mouse.pos
        self._turned_on = True

    def _adjust_size(self):
        assert self.master, "Tooltip is not connected to NevuObject!"
        self.size = self.master.size * self._data.initial_ratio

    def _on_hover(self, *args):
        self._turned_on = True
        self._prev_mouse_pos = mouse.pos.copy()
        self._anim_manager = None
        self._counter.reset()
        self._counter_opened.reset()

    def _update(self, *args):
        assert self.master, "Tooltip is not connected to NevuObject!"
        if not self._turned_on:
            if overlay.has_element(self):
                self._off()
            return

        new_pos = mouse.pos.copy()
        moved = new_pos.x != self._prev_mouse_pos.x or new_pos.y != self._prev_mouse_pos.y
        self._prev_mouse_pos = new_pos

        if self._anim_manager is not None:
            self._anim_manager.update()
            anim_pos = self._anim_manager.get("pos")
            if anim_pos is not None:
                if anim_pos.x != self._old_coord.x or anim_pos.y != self._old_coord.y:
                    self._old_coord = anim_pos.copy()
                    self._on()
            else:
                self._anim_manager = None
            return

        if moved:
            self._counter.reset()
            self._counter_opened.reset()
            return

        if overlay.has_element(self):
            if self._old_coord != new_pos:
                self._counter_opened.inc(time.dt)
                if self._counter_opened.ended:
                    self._move_to_mouse(new_pos)
        else:
            self._counter.inc(time.dt)
            if self._counter.ended:
                self._move_to_mouse(new_pos)

    def _move_to_mouse(self, new_pos: Vector2):
        self._counter.reset()
        self._counter_opened.reset()

        if self._old_coord.x == 0 and self._old_coord.y == 0:
            self._old_coord = new_pos.copy()
            self._on()
            return

        if self._anim_manager is None:
            self._anim_manager = AnimationManager(warn=False)

        anim = Vector2Animation(self._old_coord.copy(), new_pos.copy(), 0.2, smootherstep)
        self._anim_manager.bind("move", "pos", anim)
        self._anim_manager.call("move")

    def _connect_to_master(self, master: NevuObject):
        self.master = weakref.proxy(master)
        assert self.master, "Tooltip is not connected to NevuObject!"
        self.master.add_first_update_action(self._adjust_size)
        self.master._system_callbacks.bind(Bind.Unhover, self._off, weak = True)
        self.master._system_callbacks.bind(Bind.Update, self._update, weak = True)
        self.master._system_callbacks.bind(Bind.Hover, self._on_hover, weak = True)
        self.master._system_callbacks.bind(Bind.Click, self._off, weak = True)

    def copy(self) -> Tooltip:
        return Tooltip(self._title, self._content, self._ratio, self._style)
