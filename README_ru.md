<div align="center">

\[[English](https://github.com/GolemBebrov/nevu-ui/blob/main/README.md)\] \[[Русский](https://github.com/GolemBebrov/nevu-ui/blob/main/README_ru.md)\]

</div>

<p align="center">
  <img src="https://raw.githubusercontent.com/GolemBebrov/nevu-ui/main/assets/title.png" alt="Nevu UI" width="600">
</p>

[![License: MIT](https://img.shields.io/badge/Лицензия-MIT-orange.svg)](https://github.com/GolemBebrov/nevu-ui/blob/main/LICENSE)
[![Документация](https://img.shields.io/badge/Документация-blue.svg)](https://golembebrov.github.io/nevu-docs/)
[![Python](https://img.shields.io/badge/Python-3.12+-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![Звёзды](https://img.shields.io/github/stars/GolemBebrov/nevu-ui?label=Звёзды&logo=github&color=gold)](https://github.com/GolemBebrov/nevu-ui/stargazers)
[![Last Commit](https://img.shields.io/github/last-commit/GolemBebrov/nevu-ui?label=Обновлено&logo=github)](https://github.com/GolemBebrov/nevu-ui/commits/main)
[![PyPI Version](https://img.shields.io/pypi/v/nevu-ui?color=blue&logo=pypi&logoColor=white)](https://pypi.org/project/nevu-ui/)

**Nevu UI** - это Python библиотека для создания интерфейсов в играх и приложениях на базе `pygame-ce` и `raylib`, вот что в ней есть:
* Набор макетов и виджетов для создания интерфейса (см. [доступные элементы](#доступные-элементы))
* Декларативная и императивная парадигмы создания интерфейсов
* Анимации разных типов с привязкой к какому либо событию
* Можно встроить в готовую программу и контролировать обновление/отрисовку самостоятельно

# Установка
## Зависимости:
  `Python >= 3.12`
  * Для Сборки:
    * `setuptools`
    * `Cython`
    * `numpy`
  * Для Запуска:
    * `numpy`
  * Не обязательные библиотеки:
    * `pygame-ce`
    * `raylib`
    * `pyyaml` 
 ## Установка через pip
 ```bash
 pip install "nevu-ui[all]"
 ```

# Примеры:
    
![Пример1](https://raw.githubusercontent.com/GolemBebrov/nevu-ui/main/assets/test_grid.png)
![Пример2](https://raw.githubusercontent.com/GolemBebrov/nevu-ui/main/assets/test_main.png)
![Пример3](https://raw.githubusercontent.com/GolemBebrov/nevu-ui/main/assets/showcase.webp)

## Примеры кода
### Декларативный:

```python
import pygame
import nevu_ui as ui

pygame.init()

# Главное окно приложения
window = ui.Window(size=(400, 300), title="nevu-window")

# Настроим визуальные параметры
style = ui.Style(
    border_radius=20,
    colortheme=ui.ColorThemeLibrary.material3_dark
)

# Главный контейнер
menu = ui.Menu(window, size=ui.fill_all, style=style,
    main_layout=ui.Grid(
        {   
            # Создаем кнопку внутри ячейки 2, 2 (считая с 1)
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

### Императивный:

```python
import pygame
import nevu_ui as ui

pygame.init()

# Главное окно приложения
window = ui.Window(size=(400, 300), title="nevu-window")

# Настроим визуальные параметры
style = ui.Style(
    border_radius=20,
    colortheme=ui.ColorThemeLibrary.material3_dark
)

# Главный контейнер
menu = ui.Menu(window, size=(100%ui.vw, 100%ui.vh), style=style)

grid = ui.Grid(size=ui.fill_all, row=3, column=3)

button = ui.Button(
    text="Click me!",
    function=lambda: print("You clicked!"),
    size=(50%ui.fill, 20%ui.fill),
    style=style
)

# Кладем кнопку в ячейку с координатами 2, 2 (считая от 1)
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

### Результат обоих примеров:
![Результат](https://raw.githubusercontent.com/GolemBebrov/nevu-ui/main/assets/result.png)

# Кастомизация
  ```python
  import nevu_ui as ui
  very_boring_style = ui.Style(border_radius=2)
  ```
  * Внешний вид настраивается через `Style`.
  * Кроме обычных значений в него можно положить `StateVariable`, он будет менятся в зависимости от состояния виджета
  ```python
  import nevu_ui as ui
  still_boring_style = ui.Style(
      br=ui.StateVariable(
          static=10,
          hover=20,
          active=25
      )
  )
  ```
  > Если что br это шорткат для border_radius
  * Также можно создавать новые стили на основе старых
  ```python
  import nevu_ui as ui
  boring_style = ui.Style(br=10, bw=2)
  cool_style = boring_style(bw=0)
  ```

# Правила размера
  ```python
  from nevu_ui import vw, fill, Widget
  Widget(size=(30%vw, 50%fill))
  ```
  * Это относительные величины для указания первоначального размера обьекта
  * `vw`/`vh` - проценты ширины/высоты окна
  * `fillx`/`filly`/`fill` - проценты ширины/высоты/размера родителя, не работает в `Stack` и `Flex` макетах
  * `gcw`/`gch`/`gc` - проценты ширины/высоты/размера ячейки сетки, работает ТОЛЬКО внутри `Grid`
  * `auto` - авто определение на основе контента, пока что работает только в `Label`
  > Можно добавить к любому правилу кроме `auto` префикс `c` в названии, например `cvw`. Этот префикс означает что размер будет вычислен не из начального а из текущего размера

# Анимации
  * Всего есть 4 вида анимаций: <br>
  `Vector2Animation`, `FloatAnimation`, `ColorAnimation` и `QueueAnimation`
  * Этим анимациям можно задать любую easing функцию, либо использовать одну из заготовленных:
  ```python
  import nevu_ui.presentation.animations as anims
  animation = anims.Vector2Animation(start=(10, 10), end=(20, 20), time=2.5, easing_func=anims.linear)
  ```
  * После этого ее можно записать в менеджер на какое либо действие:
  ```python
  from nevu_ui import AnimType, Bind
  manager = anims.AnimationManager()
  manager.bind(Bind.Hover, AnimType.Position, animation)
  ```

# Доступные элементы
## Макеты
* `Grid` - базовая сетка
* `Row`
* `Column`
* `Scroll` - прокручивается при переполнении
* `HScroll`
* `VScroll`
* `Stack` - расширяется при добавлении предметов
* `HStack`
* `VStack`
* `Flex` - адаптивный макет
* `HFlex`
* `VFlex`
* `CheckBoxGroup` 

## Виджеты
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

# Доступные бэкенды
* `Pygame`(исп. `pygame-ce`)
* `RayLib`(исп. `pyray`)
> Бекенд можно переключить через Window: 
> ```python 
> import nevu_ui as ui
> window = ui.Window((300, 300), backend=ui.Backend.RayLib)
> ```

## Бэкенд эксклюзивы
* Эффект волны при клике - только для `RayLib`

# Дополнительная информация
## Лицензия
Nevu UI распространяется под [лицензией MIT](https://github.com/GolemBebrov/nevu-ui/blob/main/LICENSE)
## Баги
Если вы нашли баг, пожалуйста, сообщите о нем в [Issues](https://github.com/GolemBebrov/nevu-ui/issues)
## Об Авторе
**Почта:** bebrovgolem@gmail.com<br>
**Создатель:** GolemBebrov / ГолемБебров
