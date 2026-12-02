cdef class Callbacks:
    cdef dict _storage
    cpdef unbind(self, bind_type: Bind, function: Callable[[Any], Any])
    cpdef run_noargs(self, bind_type: Bind, arg: Any)
    cdef inline void c_run(self, list callbacks_list, tuple args, dict kwargs)
    cpdef _frun(self, bind_type: Bind, tuple args, dict kwargs)
