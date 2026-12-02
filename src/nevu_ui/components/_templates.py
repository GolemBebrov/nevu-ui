from __future__ import annotations

from dataclasses import dataclass
from typing import Any, TYPE_CHECKING

if TYPE_CHECKING:
    from nevu_ui.components.nevuobject import NevuObject
from nevu_ui.core.annotations import SizeLike
from nevu_ui.core.classes import DictAccessMixin
from nevu_ui.core.enums import Align

@dataclass
class _NevuObjectTemplate(DictAccessMixin):
    size: SizeLike

@dataclass
class _WidgetTemplate(_NevuObjectTemplate): ...

@dataclass
class _LabelTemplate(_WidgetTemplate):
    text: str

@dataclass
class _ElementSwitcherTemplate(_WidgetTemplate):
    elements: Any | list | None = None

@dataclass
class _SwitchTemplate(_WidgetTemplate):
    state: bool


@dataclass
class _LayoutTemplate(_NevuObjectTemplate):
    content: list | None = None


@dataclass
class _GridTemplate(_NevuObjectTemplate):
    content: dict[tuple[int | float, int | float], NevuObject] | None = None


@dataclass
class _GridTemplateShort(_NevuObjectTemplate):
    content: dict[int | float, NevuObject] | None = None


@dataclass
class _AlignTemplate(_NevuObjectTemplate):
    content: list[tuple[Align, NevuObject]] | None = None
