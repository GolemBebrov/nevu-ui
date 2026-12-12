<div align="center">

\[[English](https://github.com/GolemBebrov/nevu-ui/blob/main/README.md)\] \[[Русский](https://github.com/GolemBebrov/nevu-ui/blob/main/README_ru.md)\]

</div>

<p align="center">
  <img src="https://raw.githubusercontent.com/GolemBebrov/nevu-ui/main/assets/title.png" alt="Nevu UI Intro Banner" width="600">
</p>

[![License: MIT](https://img.shields.io/badge/License-MIT-orange.svg)](https://github.com/GolemBebrov/nevu-ui/blob/main/LICENSE)
[![Documentation](https://img.shields.io/badge/Documentation-blue.svg)](https://golembebrov.github.io/nevu-docs/)
[![Python](https://img.shields.io/badge/Python-3.12+-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![Stars](https://img.shields.io/github/stars/GolemBebrov/nevu-ui?label=Stars&logo=github&color=gold)](https://github.com/GolemBebrov/nevu-ui/stargazers)
[![Last Commit](https://img.shields.io/github/last-commit/GolemBebrov/nevu-ui?label=Updated&logo=github)](https://github.com/GolemBebrov/nevu-ui/commits/main)
[![PyPI Version](https://img.shields.io/pypi/v/nevu-ui?color=blue&logo=pypi&logoColor=white)](https://pypi.org/project/nevu-ui/)

**Nevu UI** is a `Python` library for building interfaces in games and apps based on `pygame` and `raylib`
### Features:
*   **Layout:** a set of layouts and widgets for building the interface itself
*   **Styling:** `Style` storage for graphical settings, as well as color themes
*   **Animations:** you can bind different types of animations to an action
*   **Multi-paradigm:** supports declarative and imperative paradigms for creating interfaces
*   **Multiple backends:** supports `pyray` (i.e. `raylib`) and `pygame-ce`
*   **Embeddable:** you can embed the interface into an existing program and control updating/drawing yourself

# Examples:

![Example1](https://raw.githubusercontent.com/GolemBebrov/nevu-ui/main/assets/test_grid.png)
![Example2](https://raw.githubusercontent.com/GolemBebrov/nevu-ui/main/assets/test_main.png)
![Example3](https://raw.githubusercontent.com/GolemBebrov/nevu-ui/main/assets/showcase.webp)

## Code examples
### Declarative:

```python
import pygame
import nevu_ui as ui

pygame.init()

# Main app window
window = ui.Window(size=(400, 300), title="nevu-window")

# Style with some visual parameters
style = ui.Style(
    border_radius=20,
    colortheme=ui.ColorThemeLibrary.material3_dark
)

# Main container
menu = ui.Menu(window, size=ui.fill_all, style=style,
    main_layout=ui.Grid(
        {
            # Create a button inside cell 2, 2 (counting from 1)
            (2, 2): ui.Button(
                text="Click me!",
                function=lambda: print("You clicked!"),
                size=(50%ui.fill, 20%ui.fill),
                style=style
            )
        },
        size=ui.fill_all,
        row=3,
        column=3
    )
)

if __name__ == "__main__":
    app = ui.Manager(window, menu)
    app.run()
```

### Imperative:

```python
import pygame
import nevu_ui as ui

pygame.init()

# Main app window
window = ui.Window(size=(400, 300), title="nevu-window")

# Style with some visual parameters
style = ui.Style(
    border_radius=20,
    colortheme=ui.ColorThemeLibrary.material3_dark
)

# Main container
menu = ui.Menu(window, size=(100%ui.vw, 100%ui.vh), style=style)

grid = ui.Grid(size=ui.fill_all, row=3, column=3)

button = ui.Button(
    text="Click me!",
    function=lambda: print("You clicked!"),
    size=(50%ui.fill, 20%ui.fill),
    style=style
)

# Put the button in the cell at coordinates 2, 2 (counting from 1)
grid.add_item(button, x=2, y=2)

menu.main_layout = grid

if __name__ == "__main__":
    while True:
        events = pygame.event.get()

        window.update(events)

        menu.update()
        menu.draw()

        pygame.display.update()
```

### Result of both examples:
![Result](https://raw.githubusercontent.com/GolemBebrov/nevu-ui/main/assets/result.png)

# Specifics
## Size rules:
  ```python
  from nevu_ui import vw, fill, Widget
  Widget(size=(30%vw, 50%fill))
  ```
  * These are relative units for specifying the initial size of an object
  * `vw`/`vh` - percentages of the window width/height
  * `fillx`/`filly`/`fill` - percentages of the parent's width/height/size, doesn't work in `Stack` and `Flex` layouts
  * `gcw`/`gch`/`gc` - percentages of the grid cell's width/height/size, works ONLY inside `Grid`
  * `auto` - auto-detection based on content, currently only works in `Label`
  > **Note**: you can add a `c` prefix to any rule name except `auto`, for example `cvw`. This prefix means the size will be calculated from the current size instead of the initial one

## Animations:
  * There are 4 types of animations in total:
  1. `Vector2Animation`: vector animation
  2. `FloatAnimation`: numeric animation
  3. `ColorAnimation`: color animation
  4. `QueueAnimation`: consists of an unlimited number of animations of the same type
  * You can set any easing function for these animations, or use one of the built-in ones:
  ```python
  import nevu_ui.presentation.animations as anims
  animation = anims.Vector2Animation(start=(10, 10), end=(20, 20), time=2.5, easing_func=anims.linear)
  ```
  * After that, you can bind it in the manager to an action:
  ```python
  from nevu_ui import AnimType, Bind
  manager = anims.AnimationManager()
  manager.bind(Bind.Hover, AnimType.Position, animation)
  ```

# Installation
## Dependencies:
  `Python >= 3.12`
  * For building:
    * `setuptools`
    * `Cython`
    * `numpy`
  * For running:
    * `numpy`
  * Additional libraries:
    * `pygame-ce`
    * `raylib`
    * `pyyaml`
## Installing via pip
```bash
pip install "nevu-ui[all]"
```

# Status
## List of available elements
### Layouts
* `Grid` - basic grid
* `Row`
* `Column`
* `Scroll` - scrolls on overflow
* `HScroll`
* `VScroll`
* `Stack` - expands when adding items
* `HStack`
* `VStack`
* `Flex` - adaptive layout
* `HFlex`
* `VFlex`
* `CheckBoxGroup`

### Widgets
* `Widget`
* `Button`
* `Label`
* `Input`
* `EmptyWidget`
* `Tooltip`
* `ProgressBar`
* `Slider`
* `ElementSwitcher`
* `CheckBox`
* `Switch`

## Available backends
* `Pygame` (uses `pygame-ce`)
* `RayLib` (uses `pyray`)
> You can switch the backend through Window:
> ```python
> import nevu_ui as ui
> window = ui.Window((300, 300), backend=ui.Backend.RayLib)
> ```

## Backend exclusives
* `Ripple effect on click` - `RayLib` only

# Additional information
## License
Nevu UI is distributed under the [MIT License](https://github.com/GolemBebrov/nevu-ui/blob/main/LICENSE)
## Bugs
If you find a bug, please report it in [Issues](https://github.com/GolemBebrov/nevu-ui/issues)
## About the author
**Email:** bebrovgolem@gmail.com<br>
**Creator:** GolemBebrov
