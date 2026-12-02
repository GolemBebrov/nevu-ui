cimport cython
from libc.stdint cimport uint16_t, uint8_t
from nevu_ui.cython.vector2.vector2 cimport Vector2
from nevu_ui.cython.raylib.raylib cimport RenderTexture2D, Texture2D
from nevu_ui.core.annotations import DestLike

cdef class _NvSurfBase:
    cdef uint16_t _width
    cdef uint16_t _height
    cdef object _native
    cdef bint _loaded

    cdef void on_begin(self)
    cdef void on_end(self)
    cpdef void blit(self, object source, dest: DestLike)
    cpdef void clear(self, object color)
    cpdef void fill(self, object color)
    cpdef void kill(self)
    cpdef Vector2 get_size(self)
    cpdef int get_width(self)
    cpdef int get_height(self)

cdef class _NvSurfRaylib(_NvSurfBase):
    cdef RenderTexture2D c_native
    cdef public Texture2D c_native_texture

@cython.final
cdef class _NvSurfPygame(_NvSurfBase):
    cdef bint _use_pure_copy
    cdef uint8_t* _pixels_ptr
    cdef int _pitch

    cdef void _fast_zero_clear(self) noexcept nogil
    cdef void c_blit_fast(self, _NvSurfPygame src, int dx, int dy) noexcept
