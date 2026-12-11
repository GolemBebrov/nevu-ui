#GENERATED WITH PARAMGEN v1.0.0. DO NOT CHANGE IT MANUALLY.
from __future__ import annotations
from typing import Any, TypedDict, TYPE_CHECKING
if TYPE_CHECKING:
    from collections.abc import Callable
    from nevu_ui.components.checkbox_group import CheckBoxGroup
    from nevu_ui.components.layouts.base import BaseLayout
    from nevu_ui.components.tooltip import Tooltip
    from nevu_ui.components.widgets.widget import Widget
    from nevu_ui.core.annotations import SizeLike
    from nevu_ui.core.annotations import StyleLike
    from nevu_ui.core.classes import FlexConfig
    from nevu_ui.core.enums import Align
    from nevu_ui.core.enums import FlexJustify
    from nevu_ui.core.enums import Orientation
    from nevu_ui.core.enums import SwitchAxis
    from nevu_ui.cython.callbacks.callbacks import Callbacks
    from nevu_ui.cython.vector2.vector2 import Vector2
    from nevu_ui.presentation.animations.manager import AnimationManager
    from nevu_ui.presentation.theme import PairColorRole
    from nevu_ui.presentation.theme import TupleColorRole
    from nevu_ui.rendering.canvas import Canvas

#NevuObject
class _NevuObjectKwargsBase(TypedDict, total=False):
    id: str | None
    single_instance: bool
    canvas: Canvas | None
    tooltip: Tooltip | None
    flex_config: FlexConfig | None
    start_pos: Vector2 | tuple | list | None
    callbacks: Callbacks | dict

class _NevuObjectKwargsShort(TypedDict, total=False):
    z: int
    anim_manager: AnimationManager | None

class _NevuObjectKwargsLong(TypedDict, total=False):
    depth: int
    animation_manager: AnimationManager | None

class NevuObjectKwargsShort(_NevuObjectKwargsBase, _NevuObjectKwargsShort): ...

class NevuObjectKwargsLong(_NevuObjectKwargsBase, _NevuObjectKwargsLong): ...

class NevuObjectKwargs(NevuObjectKwargsShort, NevuObjectKwargsLong): ...

#Widget
class _WidgetKwargsBase(_NevuObjectKwargsBase, total=False):
    clickable: bool
    hoverable: bool
    draw_borders: bool
    draw_content: bool
    animate_color_change: bool

class _WidgetKwargsShort(_NevuObjectKwargsShort, total=False): ...

class _WidgetKwargsLong(_NevuObjectKwargsLong, total=False): ...

class WidgetKwargsShort(_WidgetKwargsBase, _WidgetKwargsShort): ...

class WidgetKwargsLong(_WidgetKwargsBase, _WidgetKwargsLong): ...

class WidgetKwargs(WidgetKwargsShort, WidgetKwargsLong): ...

#Label
class _LabelKwargsBase(_WidgetKwargsBase, total=False):
    words_indent: bool
    on_text_change: Callable | None

class _LabelKwargsShort(_WidgetKwargsShort, total=False): ...

class _LabelKwargsLong(_WidgetKwargsLong, total=False): ...

class LabelKwargsShort(_LabelKwargsBase, _LabelKwargsShort): ...

class LabelKwargsLong(_LabelKwargsBase, _LabelKwargsLong): ...

class LabelKwargs(LabelKwargsShort, LabelKwargsLong): ...

#Button
class _ButtonKwargsBase(_LabelKwargsBase, total=False):
    is_active: bool
    throw_errors: bool

class _ButtonKwargsShort(_LabelKwargsShort, total=False): ...

class _ButtonKwargsLong(_LabelKwargsLong, total=False): ...

class ButtonKwargsShort(_ButtonKwargsBase, _ButtonKwargsShort): ...

class ButtonKwargsLong(_ButtonKwargsBase, _ButtonKwargsLong): ...

class ButtonKwargs(ButtonKwargsShort, ButtonKwargsLong): ...

#CheckBox
class _CheckBoxKwargsBase(_WidgetKwargsBase, total=False):
    toggled: bool
    toggled_rect_opacity: int

class _CheckBoxKwargsShort(_WidgetKwargsShort, total=False):
    on_toggle: None | Callable
    toggled_scale: int | float
    group: None | CheckBoxGroup

class _CheckBoxKwargsLong(_WidgetKwargsLong, total=False):
    on_toggle_function: None | Callable
    toggled_rect_scale: int | float
    checkbox_group: None | CheckBoxGroup

class CheckBoxKwargsShort(_CheckBoxKwargsBase, _CheckBoxKwargsShort): ...

class CheckBoxKwargsLong(_CheckBoxKwargsBase, _CheckBoxKwargsLong): ...

class CheckBoxKwargs(CheckBoxKwargsShort, CheckBoxKwargsLong): ...

#ElementSwitcher
class _ElementSwitcherKwargsBase(_WidgetKwargsBase, total=False):
    on_content_change: Callable | None
    current_element_index: int
    current_index: int
    button_padding: int
    arrow_width: int
    left_text: str
    words_indent: bool
    left_key: Any
    right_text: str
    right_key: Any

class _ElementSwitcherKwargsShort(_WidgetKwargsShort, total=False): ...

class _ElementSwitcherKwargsLong(_WidgetKwargsLong, total=False): ...

class ElementSwitcherKwargsShort(_ElementSwitcherKwargsBase, _ElementSwitcherKwargsShort): ...

class ElementSwitcherKwargsLong(_ElementSwitcherKwargsBase, _ElementSwitcherKwargsLong): ...

class ElementSwitcherKwargs(ElementSwitcherKwargsShort, ElementSwitcherKwargsLong): ...

#Input
class _InputKwargsBase(_WidgetKwargsBase, total=False):
    is_active: bool
    multi_line: bool
    allow_paste: bool
    words_indent: bool
    max_characters: int | None
    blacklist: list | str | None | tuple
    whitelist: list | str | None | tuple
    padding: list | tuple
    cursor_width: int
    default: str
    placeholder: str
    on_change_function: Any

class _InputKwargsShort(_WidgetKwargsShort, total=False): ...

class _InputKwargsLong(_WidgetKwargsLong, total=False): ...

class InputKwargsShort(_InputKwargsBase, _InputKwargsShort): ...

class InputKwargsLong(_InputKwargsBase, _InputKwargsLong): ...

class InputKwargs(InputKwargsShort, InputKwargsLong): ...

#ProgressBar
class _ProgressBarKwargsBase(_WidgetKwargsBase, total=False): ...

class _ProgressBarKwargsShort(_WidgetKwargsShort, total=False):
    start: int | float
    end: int | float
    current: int | float
    on_value_change: None | Callable
    role: PairColorRole

class _ProgressBarKwargsLong(_WidgetKwargsLong, total=False):
    start_value: int | float
    end_value: int | float
    current_value: int | float
    on_current_value_change: None | Callable
    filled_rect_role: PairColorRole

class ProgressBarKwargsShort(_ProgressBarKwargsBase, _ProgressBarKwargsShort): ...

class ProgressBarKwargsLong(_ProgressBarKwargsBase, _ProgressBarKwargsLong): ...

class ProgressBarKwargs(ProgressBarKwargsShort, ProgressBarKwargsLong): ...

#Slider
class _SliderKwargsBase(_ProgressBarKwargsBase, total=False):
    step: int | float
    bar_font_role: TupleColorRole

class _SliderKwargsShort(_ProgressBarKwargsShort, total=False):
    pad_x: int
    pad_y: int

class _SliderKwargsLong(_ProgressBarKwargsLong, total=False):
    padding_x: int
    padding_y: int

class SliderKwargsShort(_SliderKwargsBase, _SliderKwargsShort): ...

class SliderKwargsLong(_SliderKwargsBase, _SliderKwargsLong): ...

class SliderKwargs(SliderKwargsShort, SliderKwargsLong): ...

#Switch
class _SwitchKwargsBase(_WidgetKwargsBase, total=False):
    axis: SwitchAxis
    on_switch_change: None | Callable
    easing_func: Callable
    circle_size: float | int

class _SwitchKwargsShort(_WidgetKwargsShort, total=False):
    anim_time: float

class _SwitchKwargsLong(_WidgetKwargsLong, total=False):
    animation_time: float

class SwitchKwargsShort(_SwitchKwargsBase, _SwitchKwargsShort): ...

class SwitchKwargsLong(_SwitchKwargsBase, _SwitchKwargsLong): ...

class SwitchKwargs(SwitchKwargsShort, SwitchKwargsLong): ...

#BaseLayout
class _BaseLayoutKwargsBase(_NevuObjectKwargsBase, total=False):
    bg_widget: Widget | None

class _BaseLayoutKwargsShort(_NevuObjectKwargsShort, total=False): ...

class _BaseLayoutKwargsLong(_NevuObjectKwargsLong, total=False): ...

class BaseLayoutKwargsShort(_BaseLayoutKwargsBase, _BaseLayoutKwargsShort): ...

class BaseLayoutKwargsLong(_BaseLayoutKwargsBase, _BaseLayoutKwargsLong): ...

class BaseLayoutKwargs(BaseLayoutKwargsShort, BaseLayoutKwargsLong): ...

#Grid
class _GridKwargsBase(_BaseLayoutKwargsBase, total=False): ...

class _GridKwargsShort(_BaseLayoutKwargsShort, total=False):
    y: int | float
    x: int | float

class _GridKwargsLong(_BaseLayoutKwargsLong, total=False):
    column: int | float
    row: int | float

class GridKwargsShort(_GridKwargsBase, _GridKwargsShort): ...

class GridKwargsLong(_GridKwargsBase, _GridKwargsLong): ...

class GridKwargs(GridKwargsShort, GridKwargsLong): ...

#Stack
class _StackKwargsBase(_BaseLayoutKwargsBase, total=False):
    spacing: int | float
    basic_alignment: Align
    orientation: Orientation

class _StackKwargsShort(_BaseLayoutKwargsShort, total=False): ...

class _StackKwargsLong(_BaseLayoutKwargsLong, total=False): ...

class StackKwargsShort(_StackKwargsBase, _StackKwargsShort): ...

class StackKwargsLong(_StackKwargsBase, _StackKwargsLong): ...

class StackKwargs(StackKwargsShort, StackKwargsLong): ...

#Scroll
class _ScrollKwargsBase(_BaseLayoutKwargsBase, total=False):
    key_power: int | float
    scroll_power: int | float
    inverted_scrolling: bool
    scrollbar_relative_size: Vector2 | None
    basic_alignment: Align | None
    append_key: Any
    descend_key: Any
    spacing: int | float
    orientation: Orientation

class _ScrollKwargsShort(_BaseLayoutKwargsShort, total=False): ...

class _ScrollKwargsLong(_BaseLayoutKwargsLong, total=False): ...

class ScrollKwargsShort(_ScrollKwargsBase, _ScrollKwargsShort): ...

class ScrollKwargsLong(_ScrollKwargsBase, _ScrollKwargsLong): ...

class ScrollKwargs(ScrollKwargsShort, ScrollKwargsLong): ...

#Menu
class _MenuKwargsBase(_BaseLayoutKwargsBase, total=False):
    main_layout: BaseLayout | None
    centered: bool

class _MenuKwargsShort(_BaseLayoutKwargsShort, total=False): ...

class _MenuKwargsLong(_BaseLayoutKwargsLong, total=False): ...

class MenuKwargsShort(_MenuKwargsBase, _MenuKwargsShort): ...

class MenuKwargsLong(_MenuKwargsBase, _MenuKwargsLong): ...

class MenuKwargs(MenuKwargsShort, MenuKwargsLong): ...

#Flex
class _FlexKwargsBase(_BaseLayoutKwargsBase, total=False):
    orientation: Orientation
    wrap: bool
    justify_content: FlexJustify
    align_items: Align
    gap: int | float | Vector2
    max_wrap_size: int | float

class _FlexKwargsShort(_BaseLayoutKwargsShort, total=False): ...

class _FlexKwargsLong(_BaseLayoutKwargsLong, total=False): ...

class FlexKwargsShort(_FlexKwargsBase, _FlexKwargsShort): ...

class FlexKwargsLong(_FlexKwargsBase, _FlexKwargsLong): ...

class FlexKwargs(FlexKwargsShort, FlexKwargsLong): ...

class _TypedNevuObject:
    id: str | None
    single_instance: bool
    z: int
    canvas: Canvas | None
    tooltip: Tooltip | None
    flex_config: FlexConfig | None
    start_pos: Vector2
    animation_manager: AnimationManager
    callbacks: Callbacks

class _TypedWidget:
    clickable: bool
    hoverable: bool
    draw_borders: bool
    draw_content: bool
    animate_color_change: bool

class _TypedLabel:
    words_indent: bool
    on_text_change: Callable | None

class _TypedButton:
    is_active: bool
    throw_errors: bool

class _TypedCheckBox:
    on_toggle_function: None | Callable
    toggled: bool
    toggled_rect_scale: int | float
    checkbox_group: None | CheckBoxGroup
    toggled_rect_opacity: int

class _TypedElementSwitcher:
    on_content_change: Callable | None
    current_element_index: int
    button_padding: int
    arrow_width: int
    left_text: str
    words_indent: bool
    left_key: Any
    right_text: str
    right_key: Any

class _TypedInput:
    is_active: bool
    multi_line: bool
    allow_paste: bool
    words_indent: bool
    max_characters: int | None
    blacklist: list | str | None | tuple
    whitelist: list | str | None | tuple
    padding: list | tuple
    cursor_width: int
    default: str
    placeholder: str
    on_change_function: Any
    text: str

class _TypedProgressBar:
    start_value: int | float
    end_value: int | float
    current_value: int | float
    on_current_value_change: None | Callable
    filled_rect_role: PairColorRole

class _TypedSlider:
    step: int | float
    padding_x: int
    padding_y: int
    bar_font_role: TupleColorRole

class _TypedSwitch:
    axis: SwitchAxis
    on_switch_change: None | Callable
    easing_func: Callable
    animation_time: float
    circle_size: float | int

class _TypedBaseLayout:
    bg_widget: Widget | None

class _TypedGrid:
    column: int | float
    row: int | float

class _TypedStack:
    spacing: int | float
    basic_alignment: Align
    orientation: Orientation

class _TypedScroll:
    key_power: int | float
    scroll_power: int | float
    inverted_scrolling: bool
    scrollbar_relative_size: Vector2 | None
    basic_alignment: Align | None
    append_key: Any
    descend_key: Any
    spacing: int | float
    orientation: Orientation

class _TypedMenu:
    main_layout: BaseLayout | None
    centered: bool

class _TypedFlex:
    orientation: Orientation
    wrap: bool
    justify_content: FlexJustify
    align_items: Align
    gap: int | float | Vector2
    max_wrap_size: int | float

class DefaultKwargs( # type: ignore
    NevuObjectKwargs,
    WidgetKwargs,
    LabelKwargs,
    ButtonKwargs,
    CheckBoxKwargs,
    ElementSwitcherKwargs,
    InputKwargs,
    ProgressBarKwargs,
    SliderKwargs,
    SwitchKwargs,
    BaseLayoutKwargs,
    GridKwargs,
    StackKwargs,
    ScrollKwargs,
    MenuKwargs,
    FlexKwargs,
    total=False
):
    size: SizeLike
    style: StyleLike