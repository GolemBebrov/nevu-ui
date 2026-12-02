import pyray as rl

import nevu_ui as ui
from nevu_ui.core.classes import FlexConfig
from nevu_ui.core.size.units import *
from nevu_ui.components.tooltip import Tooltip
from nevu_ui.rendering.canvas import Canvas


def checkboxgroup_wrapper(checkbox: ui.CheckBox | None):
    if checkbox is None: print("You discontinued the selection"); return
    assert checkbox.id
    if "1" in checkbox.id:
        print("selected first checkbox")
    if "2" in checkbox.id:
        print("selected second checkbox")
    if "3" in checkbox.id:
        print("selected third checkbox")

def switch_test(switch, state):
    print("Changed Switch state to", state)
    if state:
        switch.style = ui.Style(colortheme=ui.ColorThemeLibrary.catppuccin_latte, br=999, bw=2)
    else:
        switch.style = ui.Style(colortheme=ui.ColorThemeLibrary.material3_dark, br=999, bw=2)

def create_test_instances():
    #ui.apply_config("structure_test.yaml", ui.ConfigLoadType.Yaml)
    rl.set_trace_log_level(rl.TraceLogLevel.LOG_WARNING)

    #test_window = ui.ConfiguredWindow()
    test_window = ui.Window((1600, 900), title = "Test Window", backend = ui.Backend.RayLib)

    widgets_style = ui.Style(
        border_radius = (100, 50, 0, 25),
        border_width = 5,
        colortheme = ui.ColorThemeLibrary.github_dark,
        font_name = ui.FontLibrary.InterRegular,
        font_size = 64
    )
    widgets_style2 = widgets_style(
        colortheme = ui.StateVariable(
            ui.ColorThemeLibrary.catppuccin_mocha,
            ui.ColorThemeLibrary.material3_dark,
            ui.ColorThemeLibrary.github_dark
        )
    )
    widget_style3 = widgets_style(
        gradient = ui.Gradient(
            [
                (ui.color.set_alpha(ui.color.White, 240), 1.2),
                (ui.color.set_alpha(ui.color.Teal, 150), 1)
            ],
            ui.LinearSide.BottomLeft
        ),
        border_radius = 50)

    test_menu = ui.Menu(test_window, (100%vw, 100%vh), widgets_style(border_radius = 10, border_width = 0, bg_image = "tests/test.jpg"))
    widgets_size = (75%vw, 35%vh)

    widget_kwargs = {"style": widgets_style, "size": widgets_size}

    checkbox_group = ui.CheckBoxGroup(single_selection=True)
    checkbox_group.on_single_toggled = checkboxgroup_wrapper

    manager = ui.animations.AnimationManager()
    anim = ui.animations.Vector2Animation(ui.Vector2(0, 0), ui.Vector2(50, 0), 0.15, ui.animations.ease_out_quad)
    anim2 = ui.animations.Vector2Animation(ui.Vector2(50, 0), ui.Vector2(0, 0), 0.15, ui.animations.ease_in_quad)
    manager.bind(ui.Bind.Hover, ui.AnimType.Position, anim)
    manager.bind(ui.Bind.Unhover, ui.AnimType.Position, anim2)

    #widgets
    widget = ui.Button(
        lambda: None,
        "some button",
        style = widget_style3(align_x = ui.Align.LEFT, align_y = ui.Align.TOP, font_role = ui.PairColorRole.Background),
        size = (50*ui.vw, 20*ui.vh),
        single_instance = False,
        callbacks = {
            ui.Bind.Click: [lambda *args: print("Click1!!", args), lambda *args: print("Click2!!", args)],
            ui.Bind.Resize: lambda *args: print("Resized!!!", args)
        }
    )
    widget.callbacks.bind(ui.Bind.Click, lambda *args: print("Click3!!", args), add_to_end = False, weak = False)

    switch = ui.Switch(True, on_switch_change = switch_test, size = (10*ui.vw, 35*ui.vh), style = widget_style3(border_radius = 250, font_role = ui.PairColorRole.Background))

    canvas = (Canvas()
        .draw_line((0, 0), ui.fill_all, 10)
        .draw_line((100%ui.fill, 0), (0, 100%ui.fill), 10)
        .draw_rect((0, 0), ui.fill_perc(50), style = ui.Style(gradient=ui.Gradient([(ui.color.Red, 100), (ui.color.White, 10), (ui.color.Aqua, 1)]), colortheme=ui.ColorThemeLibrary.material3_green, border_radius=999))
    )

    label = ui.Label("Frutiger Aero Label \n(not really)",         animation_manager=manager,size=widget_kwargs["size"], canvas = canvas, style=widget_style3(border_radius=250, font_role=ui.PairColorRole.Background), clickable=True, single_instance=True)
    input_box = ui.Input(**widget_kwargs, placeholder = "Input!", multi_line=True, tooltip = Tooltip(ratio = ui.Vector2(0.2, 0.4), title = "This is INPUT...", content = "it can: \n1. - store text! 3. - store text! \n2. - store text! 4. - store text!", style = widgets_style(font_size=20, border_radius=(0,35,35,35))))
    print(input_box.style.border_radius)
    #Faputa Approved
    rect_checkbox_row = ui.Row(
        size = (90*fill, 35*fill),
        x = 3,
        single_instance = True,
        content = {
            1: ui.CheckBox(id = "check_box1", size = 35, style = widgets_style(border_radius=17), checkbox_group=checkbox_group),
            2.2: ui.CheckBox(id = "check_box2", size = 35, style = widgets_style, checkbox_group=checkbox_group),
            3: ui.CheckBox(id = "check_box3", size = 35, style = widgets_style, checkbox_group=checkbox_group)
        },
        bg_widget = ui.Widget(ui.fill_all, z = 1, draw_content = False)
    )

    panel = ui.HScroll([label], (90*fill, 35*fill), bg_widget = ui.Widget((1, 1), style=ui.Style(bg_variant=True)), single_instance=True)

    btn_list = []
    for i in range(20):
        btn = ui.Button(lambda: print(i), f"Button {i}", (120, 50),
            style = ui.Style(text_align_y =  ui.Align.BOTTOM),
            flex_config = FlexConfig(max_size=(200, 100), min_size=(30, 25), basis=100, grow=1))
        btn_list.append(btn)
    my_flex = ui.Flex(
        *btn_list,
        orientation=ui.Orientation.Horizontal,
        wrap=True,
        justify_content=ui.FlexJustify.SpaceEvenly,
        align_items=ui.Align.TOP,
        gap=20,

    )

    element_swither = ui.ElementSwitcher(
        elements = ["ooo","an apple", "nom nom", "mehhh"],
        size = (1200, 400),
        style = ui.Style(
            font_size=20%ui.fill,
            br=(0, 180, 180, 180),
            bw=10,
            gradient=ui.Gradient([ui.color.Red, (ui.color.Blue, 1)], direction=ui.LinearSide.Top)
        ),
        clickable = True
    )

    progress_bar = ui.ProgressBar(
        widgets_size,
        widget_style3(border_radius = widgets_style2.border_radius),
        current = 50,
        role = ui.PairColorRole.SurfaceVariant,
        clickable = True
    )

    slider_bar = ui.Slider(
        (300, 300),
        widgets_style2(
            border_radius = 999,
            bw = 10,
            align_x = ui.StateVariable(ui.Align.CENTER, ui.Align.RIGHT, ui.Align.LEFT),
            font_size = 45
        ),
        start_value = 0,
        end_value = 100,
        step = 1,
        current_value = 50,
        filled_rect_role = ui.PairColorRole.SurfaceVariant,
        #tooltip = Tooltip(TooltipType.Small("Это страшная кнопка"*10), widgets_style2(font_size=10)),
        single_instance=True
    )

    showcase_widgets = [widget, switch, element_swither, panel, progress_bar, input_box, slider_bar, rect_checkbox_row, my_flex]
    styles = [widgets_style, widgets_style2, widget_style3]
    return test_window, test_menu, showcase_widgets, styles#, showcase_layouts


class NevuTest(ui.Manager):
    def __init__(self):
        self.wwindow, self.test_menu, self.showcase_widgets, self.styles = create_test_instances()

        super().__init__(self.wwindow, [self.test_menu])
        self.do_fps_test = False
        self._dirty_mode = False
        self.print_debug_fps = False
        self.max_fps = -1
        self.min_fps = 999999
        self.frame = 0
        self.start_of_check = 200
        self.middle_list = []
        self.middle_items = 5
        self.test_menu.main_layout = self.create_layout()

    def create_layout(self): ...
    def on_update(self):
        if self.do_fps_test:
            print(f"Debug: FPS-{ui.time.fps}")
        if self.print_debug_fps:
            if self.frame > self.start_of_check:
                if self.frame < self.start_of_check + self.middle_items:
                    self.middle_list.append(ui.time.fps)
                else:
                    self.middle_list.pop(0)
                    self.middle_list.append(ui.time.fps)
                self.max_fps = max(self.max_fps, ui.time.fps)
                self.min_fps = min(self.min_fps, ui.time.fps)
            print(f'frame: {self.frame} max fps:{self.max_fps}')
            print(f'frame: {self.frame} min fps:{self.min_fps}')
            if len(self.middle_list) != 0:
                print(f'frame: {self.frame} avg fps:{int(sum(self.middle_list)/len(self.middle_list))}')
            self.frame += 1

#to create test:
#   1. Override create_layout
#   2. Run it via manager.run()
#   3. Enjoy :)
