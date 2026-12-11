#GENERATED WITH PARAMGEN v1.0.0. DO NOT CHANGE IT MANUALLY.
from __future__ import annotations
from typing import Any, TypedDict, TYPE_CHECKING
from nevu_ui.core.classes import StateVariable

if TYPE_CHECKING:
    from collections.abc import Callable
    from nevu_ui.core.annotations import AnyColor
    from nevu_ui.core.enums import Align
    from nevu_ui.core.size import _SizeRule
    from nevu_ui.cython.raylib_gradient.raylib_gradient import GradientRaylib
    from nevu_ui.presentation.theme import ColorTheme
    from nevu_ui.presentation.theme import PairColorRole
    from nevu_ui.presentation.theme import SubThemeRole
    from nevu_ui.rendering.gradient import Gradient
    from nevu_ui.rendering.pygame.gradient import GradientPygame

type SVar[T] = T | StateVariable[T]

class _StyleParams(TypedDict, total=False):
    br: SVar[float | tuple[float, float, float, float]]
    border_radius: SVar[float | tuple[float, float, float, float]]
    bw: SVar[float]
    border_width: SVar[float]
    fs: SVar[float | _SizeRule]
    font_size: SVar[float | _SizeRule]
    fn: SVar[str]
    font_path: SVar[str]
    font_name: SVar[str]
    align_x: SVar[Align]
    align_y: SVar[Align]
    text_align_x: SVar[Align]
    text_align_y: SVar[Align]
    bg_image: SVar[str | None]
    background_image: SVar[str | None]
    colortheme: SVar[ColorTheme]
    gradient: SVar[Gradient | GradientPygame | GradientRaylib | None]
    color_role: SVar[SubThemeRole | None]
    subtheme_role: SVar[SubThemeRole | None]
    font_role: SVar[PairColorRole]
    bg_color: SVar[AnyColor | None]
    background_color: SVar[AnyColor | None]
    bd_color: SVar[AnyColor | None]
    border_color: SVar[AnyColor | None]
    fn_color: SVar[AnyColor | None]
    font_color: SVar[AnyColor | None]
    t_time: SVar[float]
    transition_time: SVar[float]
    t_easing: SVar[Callable]
    transition_easing: SVar[Callable]
    alt: SVar[bool]
    inverted: SVar[bool]
    glass_like: SVar[bool]
    glassy: SVar[bool]
    ripple: SVar[bool]
    ripple_effect: SVar[bool]
    bg_variant: SVar[bool]

class _TypedStyle:
    br: tuple[float, float, float, float]
    border_radius: tuple[float, float, float, float]
    bw: float
    border_width: float
    fs: float | _SizeRule
    font_size: float | _SizeRule
    fn: str
    font_path: str
    font_name: str
    align_x: Align
    align_y: Align
    text_align_x: Align
    text_align_y: Align
    bg_image: str | None
    background_image: str | None
    colortheme: ColorTheme
    gradient: Gradient | GradientPygame | GradientRaylib | None
    color_role: SubThemeRole | None
    subtheme_role: SubThemeRole | None
    font_role: PairColorRole
    bg_color: AnyColor | None
    background_color: AnyColor | None
    bd_color: AnyColor | None
    border_color: AnyColor | None
    fn_color: AnyColor | None
    font_color: AnyColor | None
    t_time: float
    transition_time: float
    t_easing: Callable
    transition_easing: Callable
    alt: bool
    inverted: bool
    glass_like: bool
    glassy: bool
    ripple: bool
    ripple_effect: bool
    bg_variant: bool

__all__ = ["_StyleParams", "_TypedStyle"]
