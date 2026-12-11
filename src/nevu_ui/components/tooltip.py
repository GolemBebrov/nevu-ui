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
    RenderReturnType,
)
from nevu_ui.overlay import overlay
from nevu_ui.presentation.theme import SubThemeRole
from nevu_ui.rendering.base_renderer import BaseRenderer, DrawBaseCall, DrawTextCall
from nevu_ui.utils import mouse, time

# include <brain.h>
# include <not bugs.h>
# include <stability.h>
# define GurrenLagann
# faputa solo sosu

@final
class Tooltip:
    def __init__(self, title: str, content: str | None = None, ratio: Vec2LikeEx | None = None, style: Style | None = None):
        self._style = copy.deepcopy(style) if style is not None else Style()
        self._parent: NevuObject | None = None
        self._title = title
        self._content = content
        if content is None:
            ratio = Vector2(ratio) if ratio is not None else Vector2(0.4, 0.2)
            self._render = self._render_simple
        else:
            ratio = Vector2(ratio) if ratio is not None else Vector2(0.6, 0.4)
            self._render = self._render_extended
        self._ratio = ratio
        self.initial_ratio = self._ratio.xy
        counter_max = 1.0
        self._counter = Counter(0, counter_max)
        self._counter_opened = Counter(0, counter_max * 0.1)
        self._old_coord: Vector2 = Vector2()
        self._prev_mouse_pos: Vector2 = Vector2()
        self._anim_manager = None
        self._turned_on = False
        self.cache = Cache()

    @property
    def _forced_renderer(self) -> BaseRenderer:
        parent = self._parent
        if not parent: raise RuntimeError("Cannot force get renderer because tooltip does not have a parent.")
        if not parent.renderer: raise RuntimeError("Cannot force get renderer because tooltip parent does not have a renderer.")
        return parent.renderer

    def _create_base_surface(self, current_size: Vector2) -> Surface:
        parent = self._parent
        assert parent
        surface = self._forced_renderer.run_base(
            DrawBaseCall(
                size=current_size,
                style=self._style,
                cache=self.cache,
                color=self._style.get_content_color(default=SubThemeRole.Tertiary),
                return_type=RenderReturnType.CreateNew,
                gradient_support=True,
                image_support=True
            )
        )
        assert surface
        return surface

    def _create_text(self, text: str, current_size: Vector2, max_size: Vector2) -> Surface:
        parent = self._parent
        assert parent
        text_args = self._forced_renderer.run_text(
            DrawTextCall(
                size=current_size,
                style=self._style,
                text=text,
                cache=self.cache,
                font_size=self._style.font_size,
                color=self._style.get_font_color(),
                return_type=RenderReturnType.CreateNew,
                max_size=max_size,
                relm=parent.relm(1),
            )
        )
        _, surface = text_args
        return surface

    def _render_simple(self) -> Surface:
        current_size = self.current_size
        title_rect = Rect(0, 0, *current_size)

        surf = self._create_base_surface(current_size)
        title_surf = self._create_text(self._title, current_size, current_size)

        title_width = title_surf.width
        title_rect[0] += current_size.x / 2 - title_width / 2

        assert surf
        surf.blit(title_surf, title_rect.get_int_tuple())

        return surf

    def _render_extended(self):
        current_size = self.current_size
        surf = self._create_base_surface(current_size)

        title_size = current_size - Vector2.from_xy(0, current_size.y / 1.3)
        content_size = current_size - Vector2.from_xy(0, title_size.y)
        title_rect = Rect(0, 0, *title_size)
        content_rect = Rect(0, title_rect.h, *content_size)

        title_surf = self._create_text(self._title, current_size, title_size)
        assert self._content
        content_surf = self._create_text(self._content, current_size, content_size)

        title_width = title_surf.width
        content_width = content_surf.width
        title_rect[0] += title_size.x / 2 - title_width / 2
        content_rect[0] += content_size.x / 2 - content_width / 2
        content_rect[1] += content_size.y / 2 - (self.current_size.y - title_size.y) / 2

        assert surf
        with surf:
            surf.blit(title_surf, (title_rect.x, title_rect.y))
            surf.blit(content_surf, (content_rect.x, content_rect.y))
        return surf

    @property
    def current_size(self) -> Vector2:
        return self.size * self._ratio

    def resize(self, resize_ratio: Vector2):
        self.cache.clear()
        self._ratio = resize_ratio

    def _off(self, *args):
        if overlay.has_element(self):
            overlay.remove_element(self)
        self._anim_manager = None
        self._old_coord = Vector2()
        self._turned_on = False

    def _on(self, *args):
        assert self._parent and self._parent.renderer, ("Tooltip is not connected to NevuObject!")
        overlay.change_element(
            self,
            self._render(),
            self._old_coord,
            2,
            strict=False,
        )
        self._prev_mouse_pos = mouse.pos
        self._turned_on = True

    def _adjust_size(self):
        assert self._parent, "Tooltip is not connected to NevuObject!"
        self.size = self._parent.size * self.initial_ratio

    def _on_hover(self, *args):
        self._turned_on = True
        self._prev_mouse_pos = mouse.pos.copy()
        self._anim_manager = None
        self._counter.reset()
        self._counter_opened.reset()

    def _update(self, *args):
        assert self._parent, "Tooltip is not connected to NevuObject!"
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

    def _connect_to_parent(self, _parent: NevuObject):
        self._parent = weakref.proxy(_parent)
        assert self._parent, "Tooltip is not connected to NevuObject!"
        self._parent.add_first_update_action(self._adjust_size)
        self._parent._system_callbacks.bind(Bind.Unhover, self._off, weak = True)
        self._parent._system_callbacks.bind(Bind.Update, self._update, weak = True)
        self._parent._system_callbacks.bind(Bind.Hover, self._on_hover, weak = True)
        self._parent._system_callbacks.bind(Bind.Click, self._off, weak = True)

    def copy(self) -> Tooltip:
        return Tooltip(self._title, self._content, self._ratio, self._style)
