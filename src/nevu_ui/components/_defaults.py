from __future__ import annotations
from typing import Unpack

from nevu_ui.core.classes import GlobalsBase
from nevu_ui.components._typehints import DefaultKwargs

class _ParamDefaults(GlobalsBase):
    def modify(self, **kwargs: Unpack[DefaultKwargs]):
        return super().modify(**kwargs)

    def modify_temp(self, **kwargs: Unpack[DefaultKwargs]):
        return super().modify_temp(**kwargs)

defaults = _ParamDefaults()
