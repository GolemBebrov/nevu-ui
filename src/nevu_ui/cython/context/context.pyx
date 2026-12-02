from nevu_ui.cython.nevucobject.nevucobject cimport NevuCobject
from typing import TYPE_CHECKING
if TYPE_CHECKING:
    from nevu_ui.components.layouts.menu import Menu
    from nevu_ui.window import Window
    from nevu_ui.window import _IsNamespace
from nevu_ui.cython.surface import Surface
from nevu_ui.cython.surface.surface cimport _NvSurfBase
cimport cython

@cython.final
cdef class Context:
    def __init__(self, *, window: Window | None = None, menu: Menu | None = None):
        self.window = window
        self.menu = menu

    cdef inline bint c_is_complete(self):
        return self.window is not None and self.menu is not None and self.menu.surface is not None

    cdef inline _NvSurfBase c_get_surface(self):
        if self.menu is None:
            raise RuntimeError("Cannot get surface from Context without menu.")
        return self.menu.surface

    @property
    def complete(self) -> bool:
        return self.c_is_complete()

    @property
    def surface(self) -> _NvSurfBase:
        return self.c_get_surface()

    @property
    def backend(self) -> _IsNamespace:
        if self.window is None:
            raise RuntimeError("Cannot get backend from Context without window.")
        return self.window.renderer_type

    cpdef void clear(self):
        self.window = None
        self.menu = None
