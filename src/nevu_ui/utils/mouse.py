from typing import final

import nevu_ui.core.modules as md
from nevu_ui.core.enums import Backend, PressType
from nevu_ui.cython.vector2 import Vector2
from nevu_ui.cython.raylib.raylib import get_mouse_position, is_mouse_button_down, is_mouse_button_pressed, is_mouse_button_up
from typing import TYPE_CHECKING

class _BaseMouse:
    __slots__ = (
        "_mouse_keys",
        "_states",
        "_up_states",
        "_wheel_side",
        "dragging",
        "pos",
        "wheel_y",
    )

    def __init__(self):
        self.pos: Vector2 = Vector2.from_xy(0, 0)
        self._wheel_side: PressType = PressType.WheelStill
        self._states: list[PressType] = [PressType.Still, PressType.Still, PressType.Still]
        self._up_states: set[PressType] = {PressType.Still, PressType.Up}
        self.dragging: bool = False
        self.wheel_y: float = 0

    # === Left props ===
    @property
    def left_up(self):
        return self._states[0] == PressType.Up

    @property
    def left_fdown(self):
        return self._states[0] == PressType.Fdown

    @property
    def left_down(self):
        return self._states[0] == PressType.Down

    @property
    def left_still(self):
        return self._states[0] == PressType.Still

        # === Center props ===

    @property
    def center_up(self):
        return self._states[1] == PressType.Up

    @property
    def center_fdown(self):
        return self._states[1] == PressType.Fdown

    @property
    def center_down(self):
        return self._states[1] == PressType.Down

    @property
    def center_still(self):
        return self._states[1] == PressType.Still

        # === Right props ===

    @property
    def right_up(self):
        return self._states[2] == PressType.Up

    @property
    def right_fdown(self):
        return self._states[2] == PressType.Fdown

    @property
    def right_down(self):
        return self._states[2] == PressType.Down

    @property
    def right_still(self):
        return self._states[2] == PressType.Still

        # === Any props ===

    @property
    def any_down(self):
        return self.left_down or self.right_down or self.center_down

    @property
    def any_fdown(self):
        return self.left_fdown or self.right_fdown or self.center_fdown

    @property
    def any_up(self):
        return self.left_up or self.right_up or self.center_up

        # === Wheel props ===

    @property
    def wheel_up(self):
        return self._wheel_side == PressType.WheelUp

    @property
    def wheel_down(self):
        return self._wheel_side == PressType.WheelDown

    @property
    def wheel_still(self):
        return self._wheel_side == PressType.WheelStill

    @property
    def wheel_side(self):
        return self._wheel_side

    @property
    def any_wheel(self):
        return self._wheel_side in (PressType.WheelDown, PressType.WheelUp)

    def update(self, events: list | None = None) -> None: ...

@final
class PygameMouse(_BaseMouse):
    def update_wheel(self, events) -> None:
        wheel_event_found = False
        MouseWheelType = md.pygame.MOUSEWHEEL
        for event in events:
            if event.type == MouseWheelType:
                wheel_event_found = True
                y: float = event.y
                new_wheel_y: float = y
                if new_wheel_y > 0:
                    self._wheel_side = PressType.WheelUp
                elif new_wheel_y < 0:
                    self._wheel_side = PressType.WheelDown
                else:
                    self._wheel_side = PressType.WheelStill
                self.wheel_y += event.y
                break
        if not wheel_event_found:
            self._wheel_side = PressType.WheelStill

    def update(self, events: list | None = None) -> None:
        if self.left_fdown:
            self.dragging = True
        elif self.left_up:
            self.dragging = False
        mouse = md.pygame.mouse
        pos = mouse.get_pos()
        self.pos.update(pos[0], pos[1])
        pressed = mouse.get_pressed()

        if events and len(events) != 0:
            self.update_wheel(events)
        else:
            self._wheel_side = PressType.WheelStill

        states = self._states
        up_states = self._up_states

        for i in range(3):
            current_state = states[i]
            is_up = current_state in up_states
            if pressed[i]:
                states[i] = PressType.Fdown if is_up else PressType.Down
            else:
                states[i] = PressType.Still if is_up else PressType.Up

@final
class RaylibMouse(_BaseMouse):
    def __init__(self):
        super().__init__()
        self._mouse_keys = tuple(
            enumerate(
                (
                    md.rl.MouseButton.MOUSE_BUTTON_LEFT,
                    md.rl.MouseButton.MOUSE_BUTTON_MIDDLE,
                    md.rl.MouseButton.MOUSE_BUTTON_RIGHT,
                )
            )
        )

    def update_wheel(self) -> None:  # type: ignore
        wheel_y = md.rl.get_mouse_wheel_move_v().y
        if wheel_y > 0:
            self._wheel_side = PressType.WheelUp
        elif wheel_y < 0:
            self._wheel_side = PressType.WheelDown
        else:
            self._wheel_side = PressType.WheelStill
        self.wheel_y = wheel_y

    def update(self, *args, **kwargs) -> None:  # type: ignore
        self.update_wheel()
        if is_mouse_button_pressed(0):
            self.dragging = True
        elif is_mouse_button_up(0):
            self.dragging = False

        states = self._states
        up_states = self._up_states
        m_btn_down = is_mouse_button_down

        for i, button in self._mouse_keys:
            state = states[i]
            is_up = state in up_states
            if m_btn_down(button):
                states[i] = PressType.Fdown if is_up else PressType.Down
            else:
                states[i] = PressType.Still if is_up else PressType.Up

        screen_pos = get_mouse_position()
        self.pos.update(screen_pos.x, screen_pos.y)

class _MouseProxyImpl:
    __slots__ = ("_backend_mouse",)
    def __init__(self) -> None:
        self._backend_mouse: _BaseMouse | None = None

    def select(self, backend: Backend) -> None:
        match backend:
            case Backend.Pygame:
                self._backend_mouse = PygameMouse()
            case Backend.RayLib:
                self._backend_mouse = RaylibMouse()

    def _get_initialized_error(self):
        return RuntimeError("Mouse backend was not initialized! Call select() first.")

    def update(self, events: list | None = None) -> None:
        if self._backend_mouse is None:
            raise self._get_initialized_error()
        self._backend_mouse.update(events)

    def __getattr__(self, name: str):
        if self._backend_mouse is None:
            raise self._get_initialized_error()
        return getattr(self._backend_mouse, name)

    def __setattr__(self, name: str, value) -> None:
        if name == "_backend_mouse":
            object.__setattr__(self, name, value)
            return
        if self._backend_mouse is None:
            raise self._get_initialized_error()
        setattr(self._backend_mouse, name, value)


if TYPE_CHECKING:
    class _MouseProxy(_BaseMouse):
        def select(self, backend: Backend) -> None: ...
    mouse: _MouseProxy
else:
    mouse = _MouseProxyImpl()
