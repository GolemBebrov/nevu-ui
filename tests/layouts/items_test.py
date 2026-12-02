
import nevu_ui as ui
import pyray as rl

rl.set_trace_log_level(rl.TraceLogLevel.LOG_ERROR)

class App(ui.Manager):
    def __init__(self):
        window = ui.Window(
            (1600, 900), backend=ui.Backend.RayLib
        )
        style = ui.Style(
            br=ui.StateVariable(5, 12, 8),
            bw=ui.StateVariable(0, 3, 1),
            colortheme=ui.ColorThemeLibrary.dracula,
            font_size=28,
            font_name = "tests/vk_font.ttf",
            transition_easing=ui.animations.smoothstep,
            transition_time=0.3
        )
        ui.nevu_object_defaults.modify(size=(10 % ui.vw, 5 % ui.vh), style=style)
        c = 0
        ov_label = ui.Label("Equpped: None", style=style(align_x=ui.Align.LEFT),
            size=(15 % ui.vw, 5 % ui.vh), single_instance=True, draw_borders=False, draw_content = False)
        def set_ov_value(text):
            ov_label.text = f"Equpped: {text}"

        ov_lay = ui.Flex(ov_label, single_instance=True)
        ov_lay.coordinates = ui.Vector2(30, 50)

        def delete_item(item):
            scrollable.kill_item(item)

        def add_label():
            nonlocal c
            c += 1
            label = ui.Label(f"Item: {c}", size=ui.auto + (15, 8), subtheme_role=ui.SubThemeRole.Primary)

            row = ui.Flex(single_instance = True)
            b1 = ui.Button(lambda item = row: delete_item(row), "rm -rf /*", size=ui.auto + (25, 8), subtheme_role=ui.SubThemeRole.Error)
            b2 = ui.Button(lambda c = c: set_ov_value(c), "Equip", size=ui.auto + (50, 8), subtheme_role=ui.SubThemeRole.Tertiary)
            row.add_items([
                label, b1, b2
            ])
            scrollable.add_item(row)


        scrollable = ui.VScroll([ui.Flex(ui.Button(add_label, "add"))], (50%ui.vw, 100%ui.fill), basic_alignment=ui.Align.CENTER, single_instance=True)
        menu = ui.Menu(
            window,
            (1600, 900),
            style=style,
            main_layout=scrollable
        )
        scrollable.add_floating_item(ov_lay)
        super().__init__(window, menu)


if __name__ == "__main__":
    App().run()
