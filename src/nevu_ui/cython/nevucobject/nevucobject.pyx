# distutils: language = c
# cython: language_level=3
# cython: boundscheck=False
# cython: wraparound=False
# cython: cdivision=True
# cython: nonecheck=False
# cython: initializedcheck=False

from __future__ import annotations
import weakref
from nevu_ui.cython.vector2.vector2 cimport Vector2
from nevu_ui.cython.param.param cimport Param
from cpython.unicode cimport PyUnicode_READ_CHAR, PyUnicode_GET_LENGTH
from cpython.dict cimport PyDict_GetItem
from cpython.object cimport PyObject, PyObject_GenericSetAttr, PyObject_GenericGetAttr
from cpython.list cimport PyList_GET_SIZE, PyList_GET_ITEM
from nevu_ui.cython.cache.cache cimport Cache
from nevu_ui.core.state import nevu_state
from nevu_ui.cython.callbacks.callbacks import Callbacks
from nevu_ui.cython.z_system.z_system cimport ZSystem, ZRequest
from nevu_ui.cython.logic.logic cimport relm_helper, rel_helper, vec_rel_helper, get_rect
from nevu_ui.cython.rect.rect cimport Rect
from nevu_ui.core.enums import (
    HoverState, CacheType, Bind, CustomFunctions
)
from nevu_ui.cython.context.context cimport Context
from libc.stdint cimport uint8_t
cimport cython

cdef str nevucobject_setattr_underscore = "_"
cdef str nevucobject_setattr_set = "__set__"

cdef enum C_CustomFunctions:
    UpdateStart = 1 << 0
    UpdateMain = 1 << 1
    UpdateEnd = 1 << 2
    DrawStart = 1 << 3
    DrawMain = 1 << 4
    DrawEnd = 1 << 5

class WeakMethod(weakref.ref):
    __slots__ = ("_meth_name",)

    def __new__(cls, meth, callback=None):
        obj = getattr(meth, "__self__", None)
        if obj is None:
            raise TypeError(f"argument should be a bound method, not {type(meth)}")
        self = super().__new__(cls, obj, callback)
        self._meth_name = meth.__name__
        return self

    def __call__(self):
        obj = super().__call__()
        if obj is None:
            return None
        return getattr(obj, self._meth_name, None)


cdef list _clear_surfaces_whitelist = [CacheType.ImageSurface, CacheType.GradientSurface, CacheType.Surface,  CacheType.Borders, CacheType.Background, CacheType.FontLoaded, CacheType.TextArgs, CacheType.ClickTexture]
cdef Py_ssize_t _clear_surfaces_len = len(_clear_surfaces_whitelist)
@cython.freelist(32)
cdef class NevuCobject:
    def __cinit__(self, *args, **kwargs):
        self.params = list()
        self._inner_active = True
        self._blacklisted_params = list()
        self._param_links = dict()
        self._params_map = dict()
        self.cache = Cache.new()
        self._sended_z_link = False
        self._dragging = False
        self._is_kup = False
        self._kup_abandoned = False
        self._force_state_set_continue = False
        self._visible = True
        self._active = True
        self._custom_flags = 0
        self._changed = True
        self._first_update = True
        self.booted = False
        self._wait_mode = False
        self._dead = False
        self._auto_sized = False
        self.node_type = 0
        self._system_callbacks = Callbacks()
        #self._context = Context()
        self._parent = None

    def _add_custom_flags(self, int flags: CustomFunctions):
        self._custom_flags |= <uint8_t>flags

    def _remove_custom_flags(self, int flags: CustomFunctions):
        self._custom_flags &= ~<uint8_t>flags

    cpdef void _set_node_type(self, short node_type):
        self.node_type = node_type

    cpdef list _get_param_names(self):
        return list(self._params_map.keys())

    cpdef Param _find_param(self, str name):
        return self._params_map.get(name)

    cpdef void _add_param(self, str name, supported_types, default, getter, setter, int layer):
        param = Param.new(name, layer, None, default, supported_types, getter, setter)
        self.params.append(param)
        self._params_map[name] = param

    cpdef Param get_param_strict(self, str name):
        cdef PyObject* p_ptr = PyDict_GetItem(self._params_map, name)
        return <Param>p_ptr

    cpdef Param get_param(self, str name):
        cdef PyObject* p_ptr = PyDict_GetItem(self._params_map, name)

        if p_ptr == NULL:
            return None

        return <Param><object>p_ptr

    cpdef object get_param_value(self, str name):
        cdef PyObject* p_ptr = PyDict_GetItem(self._params_map, name)
        if p_ptr == NULL: return None
        cdef Param param = <Param>p_ptr
        return param.get()

    cpdef void set_param_value(self, str name, object new_value):
        cdef PyObject* p_ptr = PyDict_GetItem(self._params_map, name)
        if p_ptr == NULL:
            raise KeyError(f"Parameter '{name}' not found")
        cdef Param param = <Param>p_ptr
        param.set(new_value)

    cpdef double relx(self, double num):
        return rel_helper(num, self._resize_ratio.x, -1.0, -1.0)

    cpdef double rely(self, double num):
        return rel_helper(num, self._resize_ratio.y, -1.0, -1.0)

    cpdef double relm(self, double num):
        return relm_helper(num, self._resize_ratio.x, self._resize_ratio.y, -1.0, -1.0)

    cpdef Vector2 rel(self, Vector2 vec):
        return vec_rel_helper(vec, self._resize_ratio.x, self._resize_ratio.y)

    cpdef Rect get_rect(self):
        return get_rect(self.absolute_coordinates, self._resize_ratio, self.size)

    cpdef void set_coordinates(self, Vector2 coordinates):
        if self.coordinates == coordinates:
            return
        cdef bint need_to_set = self._coordinates_setter(coordinates) #type: ignore
        if not need_to_set: return
        self.coordinates = coordinates

    cdef inline void c_set_coords_xy(self, double x, double y) noexcept:
        if self.coordinates.x == x and self.coordinates.y == y:
            return
        cdef Vector2 new_coords = Vector2.new(x, y)
        cdef bint need_to_set = self._coordinates_setter(new_coords) #type: ignore
        if not need_to_set: return
        self.coordinates = new_coords

    cpdef void clear_all(self):
        if nevu_state.window is not None and nevu_state.window.renderer_type.raylib:
            self._clear_rl_specific()
        self.cache.c_clear()

    cpdef void clear_surfaces(self):
        if nevu_state.window is not None and nevu_state.window.renderer_type.raylib:
            self._clear_rl_specific()
        for i in range(_clear_surfaces_len):
            self.cache.c_clear_single(_clear_surfaces_whitelist[i])

    cdef inline Vector2 c_get_actual_size(self):
        return self.size * self._resize_ratio

    def get_actual_size(self) -> Vector2:
        return self.c_get_actual_size()

    cpdef void _update_start(self): ...
    cpdef void _update_main(self): ...
    cpdef void _update_end(self): ...

    cpdef void update(self):
        if not self._active or self._dead: return
        self._c_run_callbacks(Bind.BeforeUpdate)
        self._update_core()

        if self._custom_flags & UpdateStart:
            self._update_start()
        if self._custom_flags & UpdateMain:
            self._update_main()
        if self._custom_flags & UpdateEnd:
            self._update_end()

        self._update_core_end()
        self._c_run_callbacks(Bind.Update)

    cpdef void _draw_start(self): ...
    cpdef void _draw_main(self): ...
    cpdef void _draw_end(self): ...
    cpdef void draw(self):
        if not self._visible or self._wait_mode or self._dead: return
        self._changed = False
        self._c_run_callbacks(Bind.BeforeDraw)
        if self._custom_flags & DrawStart:
            self._draw_start()
        if self._custom_flags & DrawMain:
            self._draw_main()
        if self._custom_flags & DrawEnd:
            self._draw_end()
        self._c_run_callbacks(Bind.Draw)
        self._c_run_callbacks(Bind.Change)

    cdef inline void _update_core(self):
        if self.animation_manager is not None:
            self.animation_manager.update()

    cdef inline void _update_core_end(self):
        if self._inner_active and self._active and not self._sended_z_link and nevu_state.window != None:
            self._sended_z_link = True
            self._z_request = ZRequest.new(
                self,
                self._ensure_func_weak(self._hover),
                self._ensure_func_weak(self._unhover),
                self._ensure_func_weak(self._click),
                self._ensure_func_weak(self._kup),
                self._ensure_func_weak(self._kup_abandon),
                self._ensure_func_weak(self._notify),
            )
            nevu_state.window.add_request(self._z_request) # type: ignore
        if self._first_update:
            self._first_update = False
            for function in self._first_update_functions:
                if type(function).__name__ in ("ref", "WeakMethod"):
                    resolved = function()
                    if resolved is not None:
                        resolved()
                else:
                    function()
        cdef list next_frame_functions = self._next_frame_functions
        cdef Py_ssize_t n = PyList_GET_SIZE(next_frame_functions)
        if n == 0: return
        cdef Py_ssize_t i = 0
        while i < n:
            func = <object>PyList_GET_ITEM(next_frame_functions, i)
            if isinstance(func, (weakref.ref, weakref.WeakMethod)):
                func = func()
            if func:
                func()
            i += 1
        next_frame_functions.clear()

    @staticmethod
    def _ensure_func_weak(function):
        if function is None: return None

        if isinstance(function, weakref.ref):
            return function

        if hasattr(function, '__self__') and function.__self__ is not None:
            return WeakMethod(function)

        return weakref.ref(function)

    def _notify(self, bind_type: Bind, *args):
        if self.animation_manager:
            self.animation_manager.call(bind_type)
        if not self._system_callbacks: return
        if not self.callbacks: return
        self._system_callbacks.run(bind_type, self, *args)
        self.callbacks.run(bind_type, self, *args)

    cdef inline void _c_run_callbacks(self, bind_type, args = None):
        callbacks = self.callbacks
        sys_callbacks = self._system_callbacks
        if self.animation_manager:
            self.animation_manager.call(bind_type)
        cdef bint has_args = args is not None
        if sys_callbacks is not None:
            if has_args:
                sys_callbacks.run(bind_type, self, *args)
            else:
                sys_callbacks.run_noargs(bind_type, self)
        if callbacks is not None:
            if has_args:
                callbacks.run(bind_type, self, *args)
            else:
                callbacks.run_noargs(bind_type, self)

    # === Selection functions ===
    cpdef void _click(self):
        self._force_state_set_continue = True
        self.set_hover_state(HoverState.Clicked)
    cpdef void _unhover(self): self.set_hover_state(HoverState.NotHovered)
    cpdef void _hover(self): self.set_hover_state(HoverState.Hovered)
    cpdef void _kup(self):
        self._is_kup = True
        self._force_state_set_continue = True
        self.set_hover_state(HoverState.Hovered)
    cpdef void _kup_abandon(self):
        self._kup_abandoned = True
        self._force_state_set_continue = True
        self.set_hover_state(HoverState.NotHovered)
    cpdef void set_hover_state(self, value):
        if self._hover_state == value and not self._force_state_set_continue: return
        self._notify(Bind.StateChange, value)
        if self._force_state_set_continue: self._force_state_set_continue = False
        self._hover_state = value

        self.style.mark_state(value)

        if value == HoverState.Clicked:
            self._notify(Bind.Click)
        elif value == HoverState.Hovered:
            if self._is_kup:
                self._notify(Bind.KeyUp)
                self._is_kup = False
            else:
                self._notify(Bind.Hover)
        elif value == HoverState.NotHovered:
            if self._kup_abandoned:
                self._notify(Bind.KeyUpAbandon)
                self._kup_abandoned = False
            else:
                self._notify(Bind.Unhover)

        self._notify(Bind.AfterStateChange, value)

    def __getattribute__(self, name):
        cdef PyObject* param
        if PyUnicode_GET_LENGTH(name) > 0 and PyUnicode_READ_CHAR(name, 0) == 95:
            return PyObject_GenericGetAttr(self, name)
        if self._params_map is not None:
            param = PyDict_GetItem(self._params_map, name)
            if param != NULL:
                return (<Param>param).get()

        return PyObject_GenericGetAttr(self, name)

    def __setattr__(self, name, value):
        cdef object prop
        cdef PyObject* param
        cdef Param c_param

        if len(name) >= 1 and name[0] == nevucobject_setattr_underscore:
            if PyObject_GenericSetAttr(self, name, value) < 0:
                raise
            return

        prop = getattr(self.__class__, name, None)
        if prop is not None and hasattr(prop, nevucobject_setattr_set):
            prop.__set__(self, value)
            return

        if self._params_map is not None:
            param = PyDict_GetItem(self._params_map, name)
            if param != NULL:
                c_param = <Param><object>param
                c_param.set(value)
                return

        if PyObject_GenericSetAttr(self, name, value) < 0:
            raise

    def _connect_to(self, NevuCobject parent, Context ctx = None):
        self._parent = parent
        self._context = ctx if ctx is not None else self._context

    def _connect(self, NevuCobject child):
        child._connect_to(self, self._context)

    def _connect_to_ctx(self, Context ctx):
        self._context = ctx

    def _disconnect(self):
        self._parent = None
        self._context = None
