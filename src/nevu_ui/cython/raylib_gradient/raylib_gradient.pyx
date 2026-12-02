# distutils: language = c++

from nevu_ui.cython.vector2.vector2 cimport Vector2
from nevu_ui.cython.raylib.raylib cimport RaylibShader
import nevu_ui.core.modules as md
from nevu_ui.assets.shader import ShaderLibrary
from nevu_ui.core import GradientType, LinearSide, RadialPosition
from nevu_ui.cython.surface.surface cimport _NvSurfRaylib
from libcpp.vector cimport vector
from nevu_ui.cython.raylib.raylib cimport (
    begin_blend_mode,
    end_blend_mode,
    begin_nvshader_mode,
    end_shader_mode,
    draw_texture_pro,
    set_nvshader_value_float,
    get_nvshader_location,
    c_set_nvshader_value_vec4_v,
    c_set_nvshader_value_float_v,
    set_nvshader_value_int,
    set_nvshader_value_vec2_nvvec,
    Vector4,
    set_nvshader_value_vec2_tuple
)
from libcpp.numeric cimport accumulate
import copy

cdef inline Vector4 tuple_to_vector4(object t):
    cdef Vector4 v
    v.x = t[0] / 255.0
    v.y = t[1] / 255.0
    v.z = t[2] / 255.0
    v.w = (t[3] / 255.0) if len(t) > 3 else 1.0
    return v

cdef RaylibShader _SHARED_SHADER = None
cdef object _SHARED_BLANK_TEXTURE = None
cdef int _LOC_TYPE = -1
cdef int _LOC_ANGLE = -1
cdef int _LOC_CENTER = -1
cdef int _LOC_COLORS = -1
cdef int _LOC_STOPS = -1
cdef int _LOC_COUNT = -1
cdef int _LOC_ALPHA = -1
cdef int _LOC_SIZE = -1

cdef dict _LINEAR_ANGLE_MAP = {
    LinearSide.Right: 0.0,
    LinearSide.Left: 180.0,
    LinearSide.Bottom: 90.0,
    LinearSide.Top: 270.0,
    LinearSide.BottomRight: 45.0,
    LinearSide.TopLeft: 225.0,
    LinearSide.TopRight: 315.0,
    LinearSide.BottomLeft: 135.0,
}

cdef dict _RADIAL_CENTER_MAP = {
    RadialPosition.Center: (0.5, 0.5),
    RadialPosition.TopCenter: (0.5, 0.0),
    RadialPosition.TopLeft: (0.0, 0.0),
    RadialPosition.TopRight: (1.0, 0.0),
    RadialPosition.BottomCenter: (0.5, 1.0),
    RadialPosition.BottomLeft: (0.0, 1.0),
    RadialPosition.BottomRight: (1.0, 1.0),
}

cdef class GradientRaylib:
    cdef public list raw_colors
    cdef public object type
    cdef int _transparency
    cdef float _angle
    cdef Vector2 _center
    cdef vector[Vector4] _colors
    cdef vector[float] _stops

    def __init__(self, list colors, direction = None, angle = None, center = None, transparency = None):
        self.raw_colors = colors
        self._transparency = transparency if transparency is not None else 255

        self.type = GradientType.Linear
        self._angle = 0.0
        self._center = Vector2.new(0.5, 0.5)

        if direction is not None:
            if isinstance(direction, LinearSide):
                self.type = GradientType.Linear
                self._angle = _LINEAR_ANGLE_MAP.get(direction, 0.0)
            elif isinstance(direction, (int, float)) and not isinstance(direction, bool):
                self.type = GradientType.Linear
                self._angle = float(direction)
            elif isinstance(direction, RadialPosition):
                self.type = GradientType.Radial
                center_coords = _RADIAL_CENTER_MAP.get(direction, (0.5, 0.5))
                self._center = Vector2.new(center_coords[0], center_coords[1])
            elif isinstance(direction, Vector2) or (isinstance(direction, (tuple, list)) and len(direction) == 2):
                self.type = GradientType.Radial
                self._center = Vector2.new(direction[0], direction[1])
            else:
                raise ValueError(f"Unsupported gradient direction: {direction!r}")

        if angle is not None:
            self.type = GradientType.Linear
            self._angle = <float>angle
        if center is not None:
            self.type = GradientType.Radial
            self._center = Vector2.new(center[0], center[1])

        self._update_colors(colors)
        self._ensure_resources()

    cdef void _update_colors(self, list colors):
        self._colors.clear()
        cdef vector[float] weights
        weights.clear()

        self._colors.reserve(len(colors))
        weights.reserve(len(colors))
        for item in colors:
            if isinstance(item, tuple) and len(item) == 2 and isinstance(item[1], (int, float)):
                self._colors.push_back(tuple_to_vector4(item[0]))
                weights.push_back(float(item[1]))
            else:
                self._colors.push_back(tuple_to_vector4(item))
                weights.push_back(1.0)
        total_weight = accumulate(weights.begin(), weights.end(), 0.0)
        if total_weight <= 0:
            total_weight = 1.0

        cdef vector[float] boundaries = <vector[float]>[0.0]
        cdef float current = 0.0
        for w in weights:
            current += w / total_weight
            boundaries.push_back(current)

        self._stops = <vector[float]>[]

        n = weights.size()
        for i in range(n):
            if n == 1:
                self._stops.push_back(0.0)
            elif i == 0:
                rb = boundaries[1]
                self._stops.push_back(max(0.0, rb - min(rb, 1.0 - rb)))
            elif i == n - 1:
                lb = boundaries[i]
                self._stops.push_back(min(1.0, lb + min(lb, 1.0 - lb)))
            else:
                self._stops.push_back((boundaries[i] + boundaries[i+1]) / 2.0)

    @property
    def transparency(self):
        return self._transparency

    @transparency.setter
    def transparency(self, int value):
        self._transparency = value

    @property
    def angle(self):
        return self._angle

    @angle.setter
    def angle(self, float value):
        self._angle = value

    @property
    def center(self):
        return self._center

    @center.setter
    def center(self, value):
        if isinstance(value, Vector2):
            self._center = value
        elif isinstance(value, tuple) and len(value) == 2:
            self._center = Vector2.new(value[0], value[1])
        else:
            raise TypeError("center must be an Vector2 instance or a tuple of (x, y)")

    @property
    def colors(self):
        return self.raw_colors

    @colors.setter
    def colors(self, list value):
        self.raw_colors = value
        self._update_colors(value)

    @classmethod
    def _ensure_resources(cls):
        global _SHARED_SHADER
        global _SHARED_BLANK_TEXTURE
        global _LOC_TYPE, _LOC_ANGLE, _LOC_CENTER, _LOC_COLORS, _LOC_STOPS, _LOC_COUNT, _LOC_ALPHA, _LOC_SIZE
        if _SHARED_SHADER == None:
            _SHARED_SHADER = RaylibShader.c_create_from_code(ShaderLibrary.BaseVertex.read_text(), ShaderLibrary.StandardGradient.read_text())

            _LOC_TYPE = get_nvshader_location(_SHARED_SHADER, "gradientType")
            _LOC_ANGLE = get_nvshader_location(_SHARED_SHADER, "angle")
            _LOC_CENTER = get_nvshader_location(_SHARED_SHADER, "centerPos")
            _LOC_COLORS = get_nvshader_location(_SHARED_SHADER, "colors")
            _LOC_STOPS = get_nvshader_location(_SHARED_SHADER, "stops")
            _LOC_COUNT = get_nvshader_location(_SHARED_SHADER, "colorCount")
            _LOC_ALPHA = get_nvshader_location(_SHARED_SHADER, "alpha")
            _LOC_SIZE = get_nvshader_location(_SHARED_SHADER, "size")

        if _SHARED_BLANK_TEXTURE == None:
            img = md.rl.gen_image_color(1, 1, md.rl.WHITE)
            _SHARED_BLANK_TEXTURE = md.rl.load_texture_from_image(img)
            md.rl.unload_image(img)

    def generate_texture(self, int width, int height):
        gradient_type_int = 0 if self.type == GradientType.Linear else 1

        cdef Vector2 size = Vector2.new(width, height)
        set_nvshader_value_int(_SHARED_SHADER, _LOC_TYPE, gradient_type_int)
        set_nvshader_value_float(_SHARED_SHADER, _LOC_ANGLE, self._angle)
        set_nvshader_value_vec2_nvvec(_SHARED_SHADER, _LOC_CENTER, self._center)
        set_nvshader_value_int(_SHARED_SHADER, _LOC_COUNT, <int>self._colors.size())
        set_nvshader_value_float(_SHARED_SHADER, _LOC_ALPHA, self._transparency / 255.0)
        c_set_nvshader_value_vec4_v(_SHARED_SHADER, _LOC_COLORS, &self._colors[0] if not self._colors.empty() else NULL, <int>self._colors.size())
        c_set_nvshader_value_float_v(_SHARED_SHADER, _LOC_STOPS, &self._stops[0] if not self._stops.empty() else NULL, <int>self._stops.size())
        set_nvshader_value_vec2_nvvec(_SHARED_SHADER, _LOC_SIZE, size)

        cdef _NvSurfRaylib target = _NvSurfRaylib(size)

        with target:
            begin_blend_mode(md.rl.BlendMode.BLEND_ALPHA_PREMULTIPLY)
            begin_nvshader_mode(_SHARED_SHADER)
            target.clear((0, 0, 0, 0))

            source_rec = (0, 0, 1, 1)
            dest_rec = (0, 0, width, height)
            draw_texture_pro(_SHARED_BLANK_TEXTURE, source_rec, dest_rec, (0, 0), 0.0, (255, 255, 255, 255))

            end_shader_mode()
            end_blend_mode()
        return target

    def copy(self):
        cdef object angle = self._angle if self.type == GradientType.Linear else None
        cdef object center = (
            (self._center.x, self._center.y)
            if self.type == GradientType.Radial and self._center is not None
            else None
        )
        cdef GradientRaylib new_grad = self.__class__(
            colors=[(c if not isinstance(c, tuple) or len(c) != 2 else (c[0], c[1])) for c in self.raw_colors],
            angle=angle,
            center=center,
            transparency=self._transparency
        )
        new_grad.type = self.type
        return new_grad

    def __copy__(self):
        return self.copy()

    def __deepcopy__(self, memo):
        cdef object angle = self._angle if self.type == GradientType.Linear else None
        cdef object center = (
            (self._center.x, self._center.y)
            if self.type == GradientType.Radial and self._center is not None
            else None
        )
        cdef GradientRaylib new_grad = self.__class__(
            colors=copy.deepcopy(self.raw_colors, memo),
            angle=angle,
            center=center,
            transparency=self._transparency
        )
        new_grad.type = self.type
        memo[id(self)] = new_grad
        return new_grad


cdef class ClickGradient(GradientRaylib):
    cdef public vector[float] weights

    def __init__(self, list colors, direction = None, angle = None, center = None, transparency = None):
        if direction is None and angle is None and center is None:
            center = (0.5, 0.5)
        super().__init__(colors, direction=direction, angle=angle, center=center, transparency=transparency)

    cdef void _update_colors(self, list colors):
        self.weights.clear()
        self.weights.reserve(len(colors))
        for item in colors:
            if isinstance(item, tuple) and len(item) == 2 and isinstance(item[1], (int, float)):
                self.weights.push_back(float(item[1]))
            else:
                self.weights.push_back(1.0)

        self._colors.clear()
        self._colors.reserve(len(colors))
        for item in colors:
            if isinstance(item, tuple) and len(item) == 2 and isinstance(item[1], (int, float)):
                self._colors.push_back(tuple_to_vector4(item[0]))
            else:
                self._colors.push_back(tuple_to_vector4(item))

        self._recalculate_stops()

    def set_weight(self, int index, float weight):
        if 0 <= index < <int>self.weights.size():
            self.weights[index] = weight
            self._recalculate_stops()
        else:
            raise IndexError(f"color index out of range! Max: {self.weights.size() - 1}")

    def set_center(self, tuple center):
        self._center = Vector2.new(center[0], center[1])

    def set_center_nvvec(self, Vector2 center):
        self._center = Vector2.new(center.x, center.y)

    def _recalculate_stops(self):
        total_weight = accumulate(self.weights.begin(), self.weights.end(), 0.0)
        if total_weight <= 0:
            total_weight = 1.0

        cdef vector[float] boundaries
        boundaries.clear()
        boundaries.push_back(0.0)
        cdef float current = 0.0
        for i in range(self.weights.size()):
            w = self.weights[i]
            current += w / total_weight
            boundaries.push_back(current)

        self._stops.clear()
        cdef size_t n = self.weights.size()
        for i in range(n):
            if n == 1:
                self._stops.push_back(0.0)
            elif i == 0:
                rb = boundaries[1]
                self._stops.push_back(max(0.0, rb - min(rb, 1.0 - rb)))
            elif i == n - 1:
                lb = boundaries[i]
                self._stops.push_back(min(1.0, lb + min(lb, 1.0 - lb)))
            else:
                self._stops.push_back((boundaries[i] + boundaries[i+1]) / 2.0)

    def draw(self, float x, float y, float width, float height):
        self._ensure_resources()

        gradient_type_int = 0 if self.type == GradientType.Linear else 1
        alpha_val = (self._transparency / 255.0)

        cdef Vector2 size = Vector2.new(width, height)

        set_nvshader_value_int(_SHARED_SHADER, _LOC_TYPE, gradient_type_int)
        set_nvshader_value_float(_SHARED_SHADER, _LOC_ANGLE, self._angle)
        set_nvshader_value_vec2_tuple(_SHARED_SHADER, _LOC_CENTER, (self._center.x, self._center.y))
        set_nvshader_value_int(_SHARED_SHADER, _LOC_COUNT, <int>self._colors.size())
        set_nvshader_value_float(_SHARED_SHADER, _LOC_ALPHA, alpha_val)
        c_set_nvshader_value_vec4_v(_SHARED_SHADER, _LOC_COLORS, &self._colors[0] if not self._colors.empty() else NULL, <int>self._colors.size())
        c_set_nvshader_value_float_v(_SHARED_SHADER, _LOC_STOPS, &self._stops[0] if not self._stops.empty() else NULL, <int>self._stops.size())
        set_nvshader_value_vec2_nvvec(_SHARED_SHADER, _LOC_SIZE, size)

        begin_nvshader_mode(_SHARED_SHADER)

        source_rec = (0, 0, 1, 1)
        dest_rec = (x, y, width, height)
        draw_texture_pro(_SHARED_BLANK_TEXTURE, source_rec, dest_rec, (0, 0), 0.0, md.rl.WHITE)

        end_shader_mode()
