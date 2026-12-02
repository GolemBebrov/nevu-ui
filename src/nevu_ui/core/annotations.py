from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from nevu_ui.cython.vector2 import Vector2
    from nevu_ui.presentation.style import Style
    from nevu_ui.components.nevuobject import NevuObject

from nevu_ui.core.size import _SizeRule

VERSION = "0.10.0"

type AnyNumber = float | int
type Vec2Like = tuple[AnyNumber, AnyNumber] | list[AnyNumber]
type Vec2LikeEx = Vec2Like | Vector2
type Vec2SizeRuleLike = tuple[_SizeRule, _SizeRule] | list[_SizeRule]
type Vec2LikeFull = Vec2LikeEx | Vec2SizeRuleLike
type RectLike = tuple[AnyNumber, AnyNumber, AnyNumber, AnyNumber] | list[AnyNumber]
type DestLike = Vec2LikeEx | RectLike
type NormalizedRadiusLike = tuple[AnyNumber, AnyNumber, AnyNumber, AnyNumber]
type RadiusLike = NormalizedRadiusLike | float

type RGB = tuple[int, int, int]
type RGBA = tuple[int, int, int, int]
type RGBLike = RGB | RGBA
type HSL = tuple[float, float, float]
type HSLA = tuple[float, float, float, float]
type HSLLike = HSL | HSLA
type AnyColor = RGBLike | HSLLike

type SizeItemLike = _SizeRule | float
type SizeLike = tuple[SizeItemLike, SizeItemLike] | list[SizeItemLike] | Vec2LikeFull | None
type StyleLike = Style | str | None

type GridContentLike = dict[tuple[AnyNumber, AnyNumber], NevuObject]
type GridSingleContentLike = dict[AnyNumber, NevuObject]
type ScrollContentLike = dict
__all__ = []
