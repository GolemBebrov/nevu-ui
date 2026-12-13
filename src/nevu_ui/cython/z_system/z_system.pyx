# distutils: language = c
# cython: language_level=3
# cython: boundscheck=False
# cython: wraparound=False
# cython: cdivision=True
# cython: nonecheck=False
# cython: initializedcheck=False

import numpy as np
cimport numpy as np
cimport cython
import weakref

import nevu_ui.core.modules as md
from nevu_ui.cython.vector2.vector2 cimport Vector2
from nevu_ui.cython.rect.rect cimport Rect
from nevu_ui.cython.nevucobject.nevucobject cimport NevuCobject
from nevu_ui.core.enums import Bind
from libc.math cimport floor, round

cdef class ZRequest:
    @staticmethod
    cdef ZRequest new(
        NevuCobject link,
        on_hover_func,
        on_unhover_func,
        on_click_func,
        after_click_func,
        after_click_abandon_func,
        on_scroll_func
    ):
        cdef ZRequest req = ZRequest.__new__(ZRequest)
        req._link_ref = weakref.ref(link)
        req.on_hover_func = on_hover_func
        req.on_unhover_func = on_unhover_func
        req.on_click_func = on_click_func
        req.on_scroll_func = on_scroll_func
        req.after_click_func = after_click_func
        req.after_click_abandon_func = after_click_abandon_func
        return req

    def __init__(
        self,
        NevuCobject link,
        on_hover_func=None,
        on_unhover_func=None,
        on_click_func=None,
        after_click_func=None,
        on_keyup_abandon_func=None,
        on_scroll_func=None
    ):
        self._link_ref = weakref.ref(link)
        self.on_hover_func = on_hover_func
        self.on_unhover_func = on_unhover_func
        self.on_click_func = on_click_func
        self.on_scroll_func = on_scroll_func
        self.after_click_func = after_click_func
        self.after_click_abandon_func = after_click_abandon_func

    cdef object get_link(self):
        return self._link_ref()

cdef class ZSystem:
    def __init__(self):
        self._registered_requests = []
        self.last_hovered_request = None
        self.clicked_request = None
        self.live_requests = []
        self.is_dirty = True
        self._reset_arrays()

    cdef inline void _reset_arrays(self):
        self.rects_data = np.empty((0, 4), dtype=np.int32)
        self.z_indices = np.empty(0, dtype=np.int16)
        self.rects_view = self.rects_data
        self.z_view = self.z_indices

    cpdef void add(self, ZRequest z_request):
        self._registered_requests.append(weakref.ref(z_request))
        self.is_dirty = True

    cpdef void drop_request(self, ZRequest z_request):
        if self.last_hovered_request is z_request:
            self.last_hovered_request = None
        if self.clicked_request is z_request:
            self.clicked_request = None
        self.is_dirty = True

    cpdef void _debug_draw_raylib(self):
        cdef Py_ssize_t num_rects = self.rects_view.shape[0]
        if num_rects == 0:
            return

        cdef Py_ssize_t i
        cdef int x, y, w, h
        cdef short z
        cdef bint is_hovered, is_clicked
        cdef ZRequest req
        cdef NevuCobject link
        cdef object rl = md.rl
        cdef str widget_name, info_text

        if rl is None:
            return

        for i in range(num_rects):
            x = self.rects_view[i, 0]
            y = self.rects_view[i, 1]
            w = self.rects_view[i, 2]
            h = self.rects_view[i, 3]
            z = self.z_view[i]

            req = <ZRequest>self.live_requests[i]
            link = <NevuCobject>req.get_link()

            is_hovered = (req is self.last_hovered_request)
            is_clicked = (req is self.clicked_request)

            if is_clicked:
                fill_color = (255, 50, 50, 90)
                outline_color = (255, 60, 60, 255)
            elif is_hovered:
                fill_color = (50, 255, 50, 80)
                outline_color = (60, 255, 60, 255)
            else:
                fill_color = (0, 150, 255, 25)
                outline_color = (0, 180, 255, 180)

            if link is not None:
                widget_id = link.get_param_value("id")
                cls_name = type(link).__name__
                widget_name = f"{cls_name}#{widget_id}" if widget_id else cls_name
            else:
                widget_name = "Dead"

            info_text = f"z:{z} {widget_name} ({w}x{h})"
            if is_clicked:
                info_text += " [CLICK]"
            elif is_hovered:
                info_text += " [HOVER]"

            rl.draw_rectangle(x, y, w, h, fill_color)

            rl.draw_rectangle_lines(x, y, w, h, outline_color)

            text_bytes = info_text.encode('utf-8')
            text_w = rl.measure_text(text_bytes, 10)
            rl.draw_rectangle(x, y, text_w + 6, 14, (0, 0, 0, 200))
            rl.draw_text(text_bytes, x + 3, y + 2, 10, (255, 255, 255, 255))

    cdef void _rebuild_arrays(self):
        cdef list live_requests_refs = []
        cdef list temp_live_requests = []

        cdef object req_ref
        cdef ZRequest req
        cdef Rect current_rect
        cdef NevuCobject current_link

        self.live_requests = []

        cdef Py_ssize_t max_len = len(self._registered_requests)
        cdef np.ndarray[np.int32_t, ndim=2] new_rects = np.empty((max_len, 4), dtype=np.int32)
        cdef np.ndarray[np.int16_t, ndim=1] new_zs = np.empty(max_len, dtype=np.int16)

        cdef int[:, ::1] r_view = new_rects
        cdef short[::1] z_view = new_zs
        cdef int z_val
        cdef int x, y, x2, y2

        cdef Py_ssize_t valid_count = 0

        for req_ref in self._registered_requests:
            req = req_ref()

            if req is None: continue
            current_link = req.get_link()
            if current_link is not None and not current_link._dead and current_link._visible and current_link._active and current_link._inner_active:
                live_requests_refs.append(req_ref)
                temp_live_requests.append(req)
                current_rect = current_link.get_rect()
                x = <int>round(current_rect.x)
                y = <int>round(current_rect.y)
                x2 = <int>round(current_rect.x + current_rect.w)
                y2 = <int>round(current_rect.y + current_rect.h)
                if x < 0: x = 0
                if y < 0: y = 0
                w = x2 - x
                h = y2 - y
                if w < 0: w = 0
                if h < 0: h = 0
                r_view[valid_count, 0] = x
                r_view[valid_count, 1] = y
                r_view[valid_count, 2] = x2
                r_view[valid_count, 3] = y2
                z_val = current_link.z
                if z_val < -9999:
                    z_val = -9999
                elif z_val > 9999:
                    z_val = 9999
                z_view[valid_count] = <short>z_val
                valid_count += 1

        self._registered_requests = live_requests_refs
        self.live_requests = temp_live_requests

        if valid_count == 0:
            self._reset_arrays()
            return

        self.rects_data = new_rects[:valid_count]
        self.z_indices = new_zs[:valid_count]
        self.rects_view = self.rects_data
        self.z_view = self.z_indices

    cpdef mark_dirty(self):
        self.is_dirty = True

    cdef void c_mark_dirty(self) nogil:
        self.is_dirty = True

    cpdef list get_active_requests(self):
        if self.is_dirty:
            self._rebuild_arrays()
            self.is_dirty = False
        return list(self.live_requests)

    cpdef cycle(self, Vector2 mouse_pos, bint mouse_down, bint mouse_up, bint any_wheel, bint wheel_down):
        if self.is_dirty:
            self._rebuild_arrays()
            self.is_dirty = False

        cdef ZRequest current_winner_request = self.request_cycle(mouse_pos, any_wheel, wheel_down)
        cdef ZRequest clicked_req

        if self.clicked_request is None:
            if self.last_hovered_request is not current_winner_request:
                if self.last_hovered_request is not None:
                    if (<ZRequest>self.last_hovered_request).on_unhover_func is not None:
                        func = (<ZRequest>self.last_hovered_request).on_unhover_func()
                        if func is not None:
                            func()

                if current_winner_request is not None:
                    if current_winner_request.on_hover_func is not None:
                        func = current_winner_request.on_hover_func()
                        if func is not None:
                            func()

            self.last_hovered_request = current_winner_request

        if mouse_down and current_winner_request is not None:
            self.clicked_request = current_winner_request
            if current_winner_request.on_click_func is not None:
                func = current_winner_request.on_click_func()
                if func is not None:
                    func()

        if mouse_up:
            if self.clicked_request is not None:
                clicked_req = <ZRequest>self.clicked_request
                if clicked_req.get_link() is not None:
                    if clicked_req is current_winner_request:
                        if clicked_req.on_keyup_func is not None:
                            func = clicked_req.on_keyup_func()
                            if func is not None:
                                func()
                    else:
                        if clicked_req.on_keyup_abandon_func is not None:
                            func = clicked_req.on_keyup_abandon_func()
                            if func is not None:
                                func()
                self.clicked_request = None

    cdef ZRequest request_cycle(self, Vector2 mouse_pos, bint any_wheel, bint wheel_down):
        cdef list live_requests = self.live_requests
        cdef Py_ssize_t requests_length = len(live_requests)
        if requests_length == 0:
            return None

        cdef Py_ssize_t num_rects = self.rects_view.shape[0]
        if requests_length != num_rects:
            return None

        cdef int* rect_ptr = &self.rects_view[0, 0]
        cdef short* z_ptr = &self.z_view[0]

        cdef int mouse_x = <int>mouse_pos.data.x
        cdef int mouse_y = <int>mouse_pos.data.y
        cdef int rect_x, rect_y, rect_w, rect_h
        cdef Py_ssize_t i
        cdef Py_ssize_t best_idx = -1
        cdef short best_z = -10000
        cdef short current_z
        cdef ZRequest candidate_req
        cdef NevuCobject candidate_link

        for i in range(num_rects):
            rect_x = rect_ptr[0]
            rect_y = rect_ptr[1]
            rect_w = rect_ptr[2]
            rect_h = rect_ptr[3]
            rect_ptr += 4

            if <unsigned int>(mouse_x - rect_x) < <unsigned int>rect_w and <unsigned int>(mouse_y - rect_y) < <unsigned int>rect_h:
                current_z = z_ptr[i]

                if current_z >= best_z:
                    candidate_req = <ZRequest>live_requests[i]
                    candidate_link = candidate_req.get_link()

                    if candidate_link is None:
                        self.is_dirty = True
                        continue

                    best_z = current_z
                    best_idx = i

        if best_idx != -1:
            candidate_req = <ZRequest>live_requests[best_idx]

            if any_wheel and candidate_req.on_scroll_func is not None:
                func = candidate_req.on_scroll_func()
                if func is not None:
                    func(Bind.Scroll, wheel_down)

            return candidate_req
        return None
