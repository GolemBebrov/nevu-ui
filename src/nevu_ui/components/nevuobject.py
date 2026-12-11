from __future__ import annotations

import copy
import difflib
import weakref
from collections.abc import Callable
from typing import Any, Unpack, overload

from nevu_ui.core.annotations import RGBLike, SizeLike, StyleLike
from nevu_ui.core.classes import FlexConfig
from nevu_ui.cython.context.context import Context
from nevu_ui.presentation import color
from nevu_ui.rendering.canvas import Canvas

#Киширика киширису наносит ответный удар.
#from nevu_ui.components._typehints import KwargsLibrary, nevu_object_defaults, _NevuObjectTemplate
from nevu_ui.components._templates import _NevuObjectTemplate
from nevu_ui.components._defaults import defaults
from nevu_ui.core.error_formats import format_param_engine_error, format_nevuobject_type_error
from nevu_ui.cython.callbacks.callbacks import Callbacks
from nevu_ui.core.enums import (
    Bind,
    CacheType,
    HoverState,
    ParamLayer,
)
from nevu_ui.components._typehints import (
    NevuObjectKwargs,
    NevuObjectKwargsLong,
    NevuObjectKwargsShort,
    _TypedNevuObject
)
from nevu_ui.core.size.rules import Auto, Px
from nevu_ui.core.size import _SizeRule
from nevu_ui.core.state import nevu_state
from nevu_ui.cython import NevuCobject, Vector2, ZRequest
from nevu_ui.components.tooltip import Tooltip
from nevu_ui.presentation.animations import AnimationManager
from nevu_ui.presentation.theme import PairColorRole, SubThemeRole
from nevu_ui.presentation.style import Style
from nevu_ui.rendering.base_renderer import BaseRenderer
from nevu_ui.rendering.pygame.renderer import PygameRenderer
from nevu_ui.rendering.raylib.renderer import RaylibRenderer

global_counter = 0

def add_obj(self):
    global global_counter
    global_counter += 1
#    print(self.__class__.__name__, "added, counter:", global_counter)


def del_obj(self):
    global global_counter
    global_counter -= 1
#    print(self, "deleted, counter:", global_counter)

class NevuObject(NevuCobject, _TypedNevuObject):
    renderer: BaseRenderer
    _style: Style
    _system_callbacks: Callbacks # type: ignore
    _supports_global_size = True

    @overload
    def __init__(
        self,
        size: SizeLike,
        style: StyleLike,
        **params: Unpack[NevuObjectKwargsShort],
    ): ...
    @overload
    def __init__(
        self,
        size: SizeLike,
        style: StyleLike,
        **params: Unpack[NevuObjectKwargsLong],
    ): ...
    def __init__(
        self,
        size: SizeLike,
        style: StyleLike,
        **params: Unpack[NevuObjectKwargs],
    ):
        self.kwargs = params.copy()
        if self._supports_global_size:
            _size = size or defaults.library.get("size")
        else:
            _size = size
        if _size is None:
            raise ValueError(format_param_engine_error("size is None and no global size set", self))
        self._template = _NevuObjectTemplate(_size)
        style = style or defaults.library.get("style") or Style()
        self._first_update_functions = []

        # === Pre Init ===
        # === Flags ===
        self._init_flags()

        # === Test Flags ===
        self._init_test_flags()

        # === Constants Declaration ===
        self._declare_constants(**params)

        # === Constants L1 ===
        self._init_param_layer(ParamLayer.Top, **params)

        # === Basic Variables ===
        # === Booleans(Flags) ===
        self._init_booleans()

        # === Numerical(int, float) ===
        self._init_numerical()

        # === Lists/Vectors ===
        self._init_lists()

        # === Constants L2 ===
        self._init_param_layer(ParamLayer.Basic, **params)

        # === Complicated Variables ===
        # === Style ===
        self._init_style(style)  # type: ignore

        # === Objects ===
        self._init_objects()

        # === Constants L3 ===
        self._init_param_layer(ParamLayer.Complicated, **params)

        if __debug__:
            add_obj(self)
            weakref.finalize(self, del_obj, self.__class__.__name__)

    # === ParamEngine functions ===
    # INFO: ParamEngine Version V5.1M
    def _param_meta_require(self, *types: type):
        ... #ONLY FOR GENERATOR

    def _add_param(
        self,
        name: str,
        supported_types: tuple | Any,
        default: Any,
        getter: Callable | None = None,
        setter: Callable | None = None,
        layer=1,
        *,
        attr_type: Any = None,
        length: int = 0,
    ):
        if name.startswith("_"):
            raise ValueError(f"Param {name} in {self.__class__.__name__} cannot be private.")
        super()._add_param(
            name,
            supported_types,
            default,
            self._ensure_func_weak(getter),
            self._ensure_func_weak(setter),
            layer,
        )

    def _change_param_name(self, name: str, new_name: str):
        if name == new_name:
            return
        param_names = self._get_param_names()
        if name not in param_names:
            raise KeyError(f"Param '{name}' does not exist and cannot be renamed.")
        if new_name in param_names:
            raise ValueError(f"Param '{new_name}' already exists.")
        param = self._find_param(name)
        assert param
        param.name = new_name

    def _change_param_default(self, name: str, default: Any):
        if name not in self._get_param_names():
            raise KeyError(f"Param '{name}' does not exist and cannot be changed.")
        self.get_param_strict(name).default = default

    def _block_param(self, name: str):
        param_names = self._get_param_names()
        if name not in param_names:
            raise KeyError(f"Param '{name}' does not exist and cannot be renamed.")
        self._blacklisted_params.append(name)

    def _add_params(self):
        self._param_meta_require(Tooltip, Canvas, FlexConfig, Vector2, AnimationManager, Callbacks, SizeLike, StyleLike) #type: ignore
        self._add_param("id", str | type(None), None)
        self._add_param("single_instance", bool, True)
        self._add_param("z", int, 0, setter=self._z_setter, length=-1)
        self._add_param_link("depth", "z", length=1)
        self._add_param("canvas", Canvas | None, None, setter = self._canvas_setter, layer = ParamLayer.Lazy)
        self._add_param(
            "tooltip",
            Tooltip | type(None),
            None,
            layer=ParamLayer.Lazy,
            setter=self._tooltip_setter,
        )
        self._add_param("flex_config", FlexConfig | type(None), None)
        self._add_param("start_pos", Vector2 | tuple | list | type(None), Vector2(0, 0), layer = ParamLayer.Complicated, setter=self._start_pos_setter, attr_type = Vector2)
        self._add_param(
            "animation_manager",
            AnimationManager | type(None),
            None,
            layer=ParamLayer.Top, length=1, attr_type=AnimationManager,
        )
        self._add_param_link("anim_manager", "animation_manager", length=-1)
        self._add_param("callbacks", Callbacks | dict, Callbacks(), layer=ParamLayer.Basic, setter=self._callback_setter, attr_type=Callbacks)

    def _add_param_link(self, link_name: str, name: str, *, length: int = 0):
        self._param_links[link_name] = name

    def _preinit_params(self, layer: int):
        for param in self.params:
            if param.layer != layer:
                continue
            if param.name in self.kwargs:
                continue
            if param.value is not None:
                continue
            val = defaults.library.get(param.name)
            param.value = val if val is not None else param.default

    def _apply_params(self, current_layer: int, **kwargs):
        param_name = None
        needed_types = None
        processed = set()
        for name, value in kwargs.items():
            name = name.lower()
            param_name, needed_types, layer = self._extract_param_data(name)
            if current_layer != layer:
                continue
            if param_name in processed:
                raise ValueError(format_param_engine_error(f"Param {name}({param_name}) is already set.", self))
            self._process_param(name, param_name, needed_types, value)
            processed.add(param_name)

    def _extract_param_data(self, name):
        if name in self._get_param_names():
            param = self._find_param(name)
        elif name in self._param_links:
            param = self._find_param(self._param_links[name])
        else:
            available_param_names = ", ".join(sorted(self._get_param_names()))
            suggestion = difflib.get_close_matches(name, self._get_param_names())
            cause = f"parameter '{name}' not found"
            if suggestion:
                cause += f". did you mean {suggestion[0]}?"
            raise ValueError(
                format_param_engine_error(
                    cause,
                    self,
                    add_info="\nAvailable params:\n" + available_param_names,
                )
            )

        assert param
        return param.name, param.type, param.layer

    def _is_valid_type(self, value, needed_types):
        needed_types = (needed_types,)
        for needed_type in needed_types:
            if needed_type is Callable and callable(value): return True  # noqa: E701
            if needed_type is Any: return True  # noqa: E701
            if type(needed_type) is tuple:
                if Any in needed_type: return True  # noqa: E701
                if Callable in needed_type and callable(value): return True  # noqa: E701
            if isinstance(value, needed_type): return True  # noqa: E701
        return False

    def _process_param(self, name, param_name, needed_types, value):
        assert needed_types
        if param_name in self._get_param_names():
            if param_name in self._blacklisted_params:
                raise ValueError(format_param_engine_error(f"Param {name} is unconfigurable", self))
            if not self._is_valid_type(value, needed_types):
                type_name = getattr(needed_types, "__name__", str(needed_types))
                raise TypeError(format_nevuobject_type_error(type_name, param_name, value, self, "__init__"))
        param = self.get_param_strict(param_name)
        assert param
        param.set(value)

    # === Initialization ===
    def _system_callback_binds(self):
        self._system_callbacks.bind(Bind.BeforeCopy, _nevuobject_after_copy)
        self._system_callbacks.bind(Bind.Unhover, _nevuobject_on_unhover)
        self._system_callbacks.bind(Bind.Hover, _nevuobject_on_hover)
        self._system_callbacks.bind(Bind.Scroll, _nevuobject_on_scroll)

    def _boot_up(self): ...

    def _start_pos_setter(self, value: tuple | list | Vector2 | None):
        if value is None:
            return
        return Vector2(value)

    def _callback_setter(self, value: Callbacks | dict):
        if isinstance(value, dict):
            value = Callbacks(value)
        return value

    def _create_template(self, size: Vector2 | list):
        return _NevuObjectTemplate(size)

    def _init_flags(self): ...
    def _init_test_flags(self): ...
    def _init_numerical(self): ...

    def _declare_constants(self, **kwargs):
        self._add_params()

    def _init_param_layer(self, layer, **kwargs):
        self._preinit_params(layer)
        self._apply_params(layer, **kwargs)

    def _init_style(self, style: Style | str):
        if isinstance(style, str):
            from nevu_ui.parser.base import standart_config
            if result := standart_config.styles.get(style, None):
                self.style = result
            else:
                if not standart_config.styles:
                    raise ValueError(format_param_engine_error("No config styles found, maybe you forgot to load config", self))
                suggestions = difflib.get_close_matches(
                    style, standart_config.styles.keys()
                )
                err_msg = f"style {style} not found."
                if suggestions:
                    err_msg += f" did you mean {', '.join(suggestions)}?"
                raise ValueError(format_param_engine_error(err_msg, self))
        else:
            self.style = style

    def _init_objects(self):
        self._auto_sized_padding = None
        self._hover_state: HoverState = HoverState.NotHovered
        if self.animation_manager is not None:
            self.animation_manager = copy.deepcopy(self.animation_manager)
        else:
            self.animation_manager = AnimationManager(warn=False)
        self._z_request: ZRequest | None = None
        self._default_subtheme_role = SubThemeRole.Primary

    def _init_booleans(self):
        self._start_pos_relative_placed = isinstance(self.start_pos, list | tuple) and len(self.start_pos) == 2 \
                                          and any(isinstance(item, _SizeRule) for item in self.start_pos)

    def _init_lists(self):
        self._resize_ratio = Vector2(1, 1)
        self.coordinates = Vector2()
        self.absolute_coordinates = Vector2()
        self._next_frame_functions = []

    def _init_start(self):
        if self.booted: return  # noqa: E701
        self._wait_mode = False
        self._template.size = list(self._template.size) # type: ignore
        for i, item in enumerate(self._template.size):
            self._template.size[i] = self._handle_size_rules(item, i) # type: ignore
        if not self._wait_mode:
            self._lazy_init_wrapper(**self._template.__dict__)

    def _lazy_init_wrapper(self, *args, **kwargs):
        self._lazy_init(*args, **kwargs)
        self._init_param_layer(ParamLayer.Lazy, **self.kwargs)

    def _lazy_init(self, size):
        context = self._forced_context
        if not context.window: raise ValueError("Window not initialized.")  # noqa: E701
        if context.backend.raylib:
            self.renderer = RaylibRenderer()
        elif context.backend.pygame_like:
            self.renderer = PygameRenderer()
        self.size = size if isinstance(size, Vector2) else Vector2(size)
        self.original_size = self.size.copy()
        self._system_callback_binds()
        self.set_coordinates(self.start_pos)

    def _handle_size_rules(
        self, number: _SizeRule | float, pos: int = 0
    ) -> _SizeRule | int | float:
        if isinstance(number, _SizeRule):
            if type(number) is Px:
                return number.value
            elif type(number) is Auto:
                self._auto_sized = True
                val = number.value
                if isinstance(val, (tuple, list)) and len(val) >= 2:
                    self._auto_sized_padding = (val[0], val[1])
                elif isinstance(val, (int, float)):
                    if not hasattr(self, "_auto_sized_padding") or self._auto_sized_padding is None:
                        self._auto_sized_padding = [val, val]
                    else:
                        self._auto_sized_padding = list(self._auto_sized_padding)
                        self._auto_sized_padding[pos] = val
                        self._auto_sized_padding = tuple(self._auto_sized_padding)
                return 1
            else:
                self._wait_mode = True
        return number
    # === Utils ===
    def _scroll_pass_condition(self) -> bool:
        return True

    @property
    def _forced_context(self) -> Context:
        context = self._context
        if context and context.window and context.menu:
            return context
        raise RuntimeError("Cannot force get full context")

    @property
    def subtheme_role(self) -> SubThemeRole:
        return self.style.subtheme_role or self._default_subtheme_role

    @property
    def font_role(self) -> PairColorRole:
        return self.style.font_role or PairColorRole.InverseSurface

    def _set_inner_active(self, value: bool):
        self._inner_active = value
        if value is False:
            self._clear_z_request()
            self._sended_z_link = False
            context = self._context
            if context and context.window:
                context.window.mark_dirty()

    def _coordinates_setter(self, coordinates: Vector2) -> bool:
        return True

    def _get_correct_color(self, current_color: RGBLike, hover_state: HoverState, modify_amount: float = 0.2) -> RGBLike:
        if hover_state == HoverState.Clicked and self.clickable:
            return color.lighten(current_color, modify_amount)
        elif hover_state == HoverState.Hovered and self.hoverable:
            return color.darken(current_color, modify_amount)
        return current_color

    @property
    def wait_mode(self):
        return self._wait_mode

    @wait_mode.setter
    def wait_mode(self, value: bool):
        if self._wait_mode is True and not value:
            self._lazy_init_wrapper(**self._template.__dict__)
        self._wait_mode = value

    def add_first_update_action(self, function: Callable):
        self._first_update_functions.append(self._ensure_func_weak(function))

    def add_next_frame_action(self, function):
        self._next_frame_functions.append(self._ensure_func_weak(function))

    def get_font(self, override_size=None):
        return self.renderer.core.get_font(style=self.style, cache=self.cache, size=override_size, relative=True, relm=self.relm(1))

    @property
    def max_borderradius(self):
        return min(self._current_size_no_borders.x, self._current_size_no_borders.y) / 2

    @property
    def current_size(self) -> Vector2:
        return self.cache.get_or_exec(CacheType.CurrentSize, self._update_size)

    @property
    def _current_size_no_borders(self) -> Vector2:
        bw = self.relm(self.style.border_width)
        return self.current_size - (Vector2.from_xy(bw, bw) * 2)

    @property
    def _current_borders_size(self) -> Vector2:
        return (self.current_size - self._current_size_no_borders) / 2
    def _on_subtheme_role_change(self): ...

    @property
    def subtheme(self):
        return self.style.colortheme.get_subtheme(
            self.subtheme_role
        )

    def _tooltip_setter(self, value: Tooltip | None):
        if value:
            value = value.copy()
            value._connect_to_parent(self)
        return value

    def _z_setter(self, value):
        if value != self.z:
            context = self._context
            if context and context.window:
                context.window.mark_dirty()
        return value

    def _canvas_setter(self, value: Canvas | None):
        old_canvas = self.canvas
        if old_canvas:
            old_canvas._root = None
        if not value:
            return value
        if not value.single_instance:
            value = value.copy()
        value._connect_to_root(self)
        return value

    # === Action functions ===
    def turn_off(self, *, recursive=True):
        self.visible = False
        self.active = False

    def turn_on(self, *, recursive=True):
        self.visible = True
        self.active = True

    def show(self, *, recursive=True):
        self.visible = True

    def hide(self, *, recursive=True):
        self.visible = False

    @property
    def visible(self):
        return self._visible

    @visible.setter
    def visible(self, value: bool):
        self._visible = value
        self._on_visible_set()
        if not value:
            self._clear_z_request()
            self._sended_z_link = False
        context = self._context
        if context is not None and context.window:
            context.window.mark_dirty()

    def _on_visible_set(self): ...

    def activate(self, *, recursive=True):
        self.active = True

    def disactivate(self, *, recursive=True):
        self.active = False

    @property
    def active(self):
        return self._active

    @active.setter
    def active(self, value: bool):
        self._active = value
        if not value:
            self._clear_z_request()
            self._sended_z_link = False
        context = self._context
        if context is not None and context.window:
            context.window.mark_dirty()

    def _resize(self, resize_ratio: Vector2):
        self._resize_content(resize_ratio)
        self._notify(Bind.Resize, resize_ratio)

    def _resize_content(self, resize_ratio: Vector2):
        self._changed = True
        self._resize_ratio = resize_ratio
        self.cache.clear_single(CacheType.CurrentSize)
        if self.canvas:
            self.canvas.resolve(self)
        if self.tooltip:
            self.tooltip.resize(resize_ratio)

    @property
    def style(self) -> Style:
        return self._style # type: ignore

    @style.setter
    def style(self, style: Style):
        self._changed = True
        self._notify(Bind.BeforeStyleChange)
        self._style = copy.copy(style)
        self._notify(Bind.StyleChange)

    def _draw_end(self):
        if self.node_type == 0:
            self._draw_canvas()

    def _draw_canvas(self):
        if self.canvas and self.surface:
            self.canvas.draw(self.surface, self.renderer, self) # type: ignore

    # === Hover state ===

    @property
    def hover_state(self):
        return self._hover_state

    @hover_state.setter
    def hover_state(self, value: HoverState):
        self.set_hover_state(value)

    # === Cache update functions ===

    def _update_size(self):
        return self.rel(self.size or Vector2())

    # === Clone functions ===

    def _create_clone(self):
        cls = self.__class__
        return cls(
            self._template["size"], copy.deepcopy(self.style), **self.kwargs
        )

    def clone(self):
        new_self = self._create_clone()
        self._notify(Bind.BeforeCopy, new_self)
        self._notify(Bind.Copy)
        return new_self

    def __deepcopy__(self, *args, **kwargs):
        return self.clone()

    # === Kill functions ===
    def _clear_z_request(self):
        if self._hover_state != HoverState.NotHovered:
            self._unhover()
        if self._z_request is not None:
            self._forced_context.window.z_system.drop_request(self._z_request)
            self._z_request.on_click_func = None
            self._z_request.on_hover_func = None
            self._z_request.on_scroll_func = None
            self._z_request.on_unhover_func = None
            self._z_request.on_keyup_func = None
            self._z_request.on_keyup_abandon_func = None
            self._z_request = None

    def _clear_rl_specific(self): ...

    def _kill_base(self):
        self._dead = True
        self.visible = False
        self.active = False
        self._clear_z_request()
        if self._sended_z_link and self._context.window:
            self._context.window.z_system.mark_dirty()
            self._z_request = None # type: ignore
        self._disconnect()

    def kill(self, notify_parent: bool = True):
        if self._dead: return
        parent = self._parent
        if parent and notify_parent:
            parent._notify(Bind.BeforeItemKill, self)
        self._notify(Bind.BeforeKill)
        self._kill_base()
        self._notify(Bind.Kill)
        if parent and notify_parent:
            parent._notify(Bind.ItemKill, self)

# NOT CLASS FUNCTIONS
def _nevuobject_on_hover(self: NevuObject):
    nevu_state._hovered += 1

def _nevuobject_on_unhover(self: NevuObject):
    nevu_state._hovered -= 1

def _nevuobject_after_copy(self: NevuObject, clone: NevuObject) -> None:
    clone._active = self._active
    clone._visible = self._visible
    clone._dead = self._dead

def _nevuobject_on_scroll(self: NevuObject, side: bool):
    if not self._scroll_pass_condition():
        return
    parent = self._parent
    if parent is not None:
        parent._notify(Bind.Scroll, side)
