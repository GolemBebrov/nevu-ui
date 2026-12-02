from enum import Enum, IntEnum, IntFlag, StrEnum, auto

# Svalka
# faputa approved

class CustomFunctions(IntFlag):
    update_start = 1 << 0
    update_main = 1 << 1
    update_end = 1 << 2

    draw_start = 1 << 3
    draw_main = 1 << 4
    draw_end = 1 << 5


class FlexJustify(StrEnum):
    Start = "start"
    Center = "center"
    End = "end"
    SpaceBetween = "space_between"
    SpaceEvenly = "space_evenly"
    SpaceAround = "space_around"


class PressType(IntEnum):
    Still = 0
    Fdown = 1
    Down = 2
    Up = 3

    WheelDown = -10
    WheelUp = 10
    WheelStill = 5


class Bind(StrEnum):
    Click = "on_click"
    Hover = "on_hover"
    KeyUp = "on_keyup"
    KeyUpAbandon = "on_keyup_abandon"
    Unhover = "on_unhover"
    Scroll = "on_scroll"
    Change = "on_change"
    BeforeUpdate = "before_update"
    Update = "on_update"
    BeforeDraw = "before_draw"
    Draw = "on_draw"
    BeforeCopy = "before_copy"
    Copy = "on_copy"
    StateChange = "on_state_change"
    AfterStateChange = "after_state_change"
    BeforeStyleChange = "before_style_change"
    StyleChange = "on_style_change"
    Resize = "on_resize"

    BeforeItemKill = "before_item_kill"
    ItemKill = "on_item_kill"
    ItemSizeChange = "on_item_size_change"

    BeforeParentKill = "before_parent_kill"
    ParentKill = "on_parent_kill"

    BeforeKill = "before_kill"
    Kill = "on_kill"

    ParentRegen = "on_parent_regen"

    BeforeItemAdd = "before_item_add"
    ItemAdd = "on_item_add"

    Connect = "on_connect"
    Disconnect = "on_disconnect"

    SelfAdded = "on_self_added"

class Backend(StrEnum):
    Pygame = "pygame"
    #Sdl = "sdl" # rip because of future pygame update
    #Opengl = "opengl" #Nah bro (scull emoji)
    RayLib = "raylib"


class Align(StrEnum):
    CENTER = "center"
    LEFT = "left"
    RIGHT = "right"
    TOP = "top"
    BOTTOM = "bottom"
    STRETCH = "stretch"


class Malign(Enum):
    """This is a mirror of Align with PascalCase"""

    Center = Align.CENTER
    Left = Align.LEFT
    Right = Align.RIGHT
    Top = Align.TOP
    Bottom = Align.BOTTOM


class ParamLayer(IntEnum):
    Top = 1
    Basic = 2
    Complicated = 3
    Lazy = 4

class GradientConfig(StrEnum): ...

class LinearSide(GradientConfig):
    Right = "to right"
    Left = "to left"
    Top = "to top"
    Bottom = "to bottom"
    TopRight = "to top right"
    TopLeft = "to top left"
    BottomRight = "to bottom right"
    BottomLeft = "to bottom left"

class RadialPosition(GradientConfig):
    Center = "center"
    TopCenter = "top center"
    TopLeft = "top left"
    TopRight = "top right"
    BottomCenter = "bottom center"
    BottomLeft = "bottom left"
    BottomRight = "bottom right"


class GradientType(StrEnum):
    Linear = "linear"
    Radial = "radial"


class ResizeType(Enum):
    CropToRatio = auto()
    FillAllScreen = auto()
    ResizeFromOriginal = auto()


class CacheType(IntEnum):
    CurrentSize = auto()

    Surface = auto()

    Gradient = auto()
    GradientSurface = auto()

    Image = auto()
    ImageSurface = auto()

    Font = auto()
    FontLoaded = auto()

    #Render layers
    Borders = auto()
    Background = auto()
    TextArgs = auto()

    TextSurface = auto()
    TextPos = auto()

    #Raylib specific
    ClickTexture = auto()

class AnimType(Enum):
    BgColor = auto()
    BdColor = auto()
    TextColor = auto()
    Size = auto()
    Position = auto()
    Opacity = auto()


class HoverState(Enum):
    NotHovered = auto()
    Hovered = auto()
    Clicked = auto()


class OvItemType(Enum):
    Texture = auto()
    DrawCall = auto()


class ConfigLoadType(StrEnum):
    Yaml = "yaml"
    Json = "json"


class RenderReturnType(StrEnum):
    Modify = "modify"
    CreateNew = "create_new"


class SwitchAxis(StrEnum):
    Vertical = "vertical"
    Horizontal = "horizontal"
    Auto = "auto"

class Orientation(StrEnum):
    Vertical = "column"
    Horizontal = "row"
    Row = "row"
    Column = "column"

    @property
    def axis(self) -> int:
        return 1 if self == Orientation.Vertical else 0

    @property
    def cross_axis(self) -> int:
        return 0 if self == Orientation.Vertical else 1
