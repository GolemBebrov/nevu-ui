from nevu_ui.cython.nevucobject.nevucobject cimport NevuCobject
from nevu_ui.cython.surface.surface cimport _NvSurfBase
cimport cython

cdef class Context:
    cdef public NevuCobject menu
    cdef public object window
    cpdef void clear(self)
    cdef inline bint c_is_complete(self)
    cdef inline _NvSurfBase c_get_surface(self)
