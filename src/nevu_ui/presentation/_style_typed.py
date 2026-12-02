#GENERATED WITH TYPED_GENERATOR
from typing import TypedDict
from collections.abc import Callable
from typing import (
    TYPE_CHECKING,
    Any,
    Iterator,
    TypeVar,
    Unpack,
    final,
)
from nevu_ui.core.annotations import RGBLike, RGBA
from nevu_ui.core.enums import Align, HoverState, Malign
from nevu_ui.core.classes import StateVariable
from nevu_ui.presentation.theme import (
    ColorSubTheme,
    ColorTheme,
    ColorThemeLibrary,
    PairColorRole,
    SubThemeRole,
)
if TYPE_CHECKING:
    from nevu_ui.rendering.gradient import Gradient
    from nevu_ui.rendering.pygame.gradient import GradientPygame
    from nevu_ui.rendering.raylib.gradient import GradientRaylib

T = TypeVar("T")
type SVar[T] = T | StateVariable[T]

class _StyleParams(TypedDict, total=False):
    border_radius: SVar[float | tuple[float, float, float, float]]
    br: SVar[float | tuple[float, float, float, float]]
    border_width: SVar[float]
    bw: SVar[float]
    font_size: SVar[float]
    fs: SVar[float]
    font_name: SVar[str]
    font_path: SVar[str]
    fn: SVar[str]
    align_x: SVar[Align | Malign]
    align_y: SVar[Align | Malign]
    text_align_x: SVar[Align | Malign]
    text_align_y: SVar[Align | Malign]
    bg_image: SVar[str]
    background_image: SVar[str]
    colortheme: SVar[ColorTheme]
    gradient: "SVar[GradientPygame | GradientRaylib | Gradient]"
    font_role: SVar[PairColorRole]
    color_role: SVar[SubThemeRole]
    subtheme_role: SVar[SubThemeRole]
    background_color: SVar[RGBLike]
    bg_color: SVar[RGBLike]
    border_color: SVar[RGBLike]
    bd_color: SVar[RGBLike]
    font_color: SVar[RGBLike]
    fn_color: SVar[RGBLike]
    transition_time: SVar[float | None]
    tt: SVar[float | None]
    t_time: SVar[float | None]
    transition_easing: SVar[Callable | None]
    te: SVar[Callable | None]
    t_easing: SVar[Callable | None]
    alt: SVar[bool]
    inverted: SVar[bool]
    glass_like: SVar[bool]
    glassy: SVar[bool]
    ripple: SVar[bool]
    ripple_effect: SVar[bool]
    bg_variant: SVar[bool]

class _TypedStyle:
    #===PARAMS===
    border_radius: float | tuple[float, float, float, float]
    br: float | tuple[float, float, float, float]
    border_width: float
    bw: float
    font_size: float
    fs: float
    font_name: str
    font_path: str
    fn: str
    align_x: Align | Malign
    align_y: Align | Malign
    text_align_x: Align | Malign
    text_align_y: Align | Malign
    bg_image: str
    background_image: str
    colortheme: ColorTheme
    gradient: "GradientPygame | GradientRaylib | Gradient"
    font_role: PairColorRole
    color_role: SubThemeRole
    subtheme_role: SubThemeRole
    background_color: RGBLike
    bg_color: RGBLike
    border_color: RGBLike
    bd_color: RGBLike
    font_color: RGBLike
    fn_color: RGBLike
    transition_time: float
    tt: float
    t_time: float
    transition_easing: Callable | None
    te: Callable | None
    t_easing: Callable | None
    alt: bool
    inverted: bool
    glass_like: bool
    glassy: bool
    ripple: bool
    ripple_effect: bool
    bg_variant: bool
    #===PARAMS===

__all__ = ["_StyleParams", "_TypedStyle"]
