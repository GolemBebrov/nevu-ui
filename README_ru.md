<p align="center">
  <img src="assets/title.png" alt="Nevu UI Intro Banner" width="800" />
</p>

[![License: MIT](https://img.shields.io/badge/license-MIT-orange.svg)](LICENSE)
[![Документация](https://img.shields.io/badge/docs-nevu--docs-blue.svg)](https://golembebrov.github.io/nevu-docs/)

<a href="https://golembebrov.github.io/nevu-docs/">Документация</a>

**Nevu UI** - это `Python` библиотека для создания интерфейсов в играх и приложениях на базе `pygame` и `raylib`
### Возможности:
*   **Верстка:** набор макетов и виджетов для создания самого интерфейса
*   **Стилизация:** хранилище графических настроек `Style`, а также цветовые темы 
*   **Анимации:** можно привязать анимации разных типов к какому либо действию 
*   **Мульти Парадигменность** поддерживаются декларативная и императивная парадигмы создания интерфейсов одновременно
*   **Мульти Бекэндность**: поддерживаются `pyray` и `pygame-ce`
*   **Встраиваемость**: можно встроить интерфейс уже в готовую программу и контролировать обновление/отрисовку самостоятельно
---

<br>

<p align="left">
  <img src="assets/RU/separator_examples.png" alt="Style banner" width="600" />
</p>

---

![Пример1](assets/test_grid.png)

---

![Пример2](assets/test_main.png)

--- 

![Пример3](assets/showcase.webp)

---

### **Примеры кода**
<h3>Декларативный:</h3>

```python
import pygame

# Импортируем nevu-ui
import nevu_ui as ui

pygame.init()

window = ui.Window(size = (400, 300), title = "nevu-window")

# Создаем стиль с какими либо визуальными параметрами
style = ui.Style(border_radius = 20, colortheme = ui.ColorThemeLibrary.material3_dark)

# Создаем главное меню
menu = ui.Menu(window, size = ui.fill_all, style = style,
    # Создаем сетку 3x3
    main_layout = ui.Grid(
        {
            (2, 2): ui.Button( # Создаем кнопку в ячейке 2, 2 (считая с 1)
                text = "Click me!",
                function = lambda: print("You clicked!"),
                size = (50 % ui.fill, 20 % ui.fill),
                style = style
            )
        },
        size = ui.fill_all,
        row = 3,
        column = 3
    )
)

if __name__ == "__main__":
    app = ui.Manager(window, [menu])
    app.run() # Запускаем главный цикл
```

<h3>Императивный:</h3>

```python
import pygame

# Импортируем nevu-ui
import nevu_ui as ui

pygame.init()

# Создаем главное окно приложения
window = ui.Window(size = (400, 300), title = "nevu-window")

# Создаем стиль с какими либо визуальными параметрами
style = ui.Style(
    border_radius = 20,
    colortheme = ui.ColorThemeLibrary.material3_dark
)

# Создаем начальный контейнер
menu = ui.Menu(window, size = (100 % ui.vw, 100 % ui.vh), style = style)

# Создаем сетку 3x3
grid = ui.Grid(size = ui.fill_all, row = 3, column = 3)

button = ui.Button(
    text = "Click me!",
    function = lambda: print("You clicked!"),
    size = (50 % ui.fill, 20 % ui.fill),
    style = style
)

# Добавляем виджет в ячейку с координатами 2, 2 (считая от 1)
grid.add_item(button, x = 2, y = 2)

# Передаем сетку в меню
menu.main_layout = grid

if __name__ == "__main__":
    while True:
        events = pygame.event.get()

        # Обновляем окно
        window.update(events)

        # Обновляем и отрисовываем menu
        menu.update()
        menu.draw()

        pygame.display.update()
```


### Результат обоих примеров:
![Пример1](assets/result.png)


<br>

<p align="left">
  <img src="assets/RU/separator_features.png" alt="Style banner" width="600" />
</p>

---

**Правила размера:** это относительные величины для указания первоначального размера обьекта:
  ```python
  from nevu_ui import vw, fill, Widget
  Widget(size=(30%vw, 50%fill))
  ```
  * `vw`/`vh` - проценты ширины/высоты окна
  * `fillx`/`filly`/`fill` - проценты ширины/высоты/размера родителя, не работает в `Stack` и `Flex` макетах
  * `gcw`/`gch`/`gc` - проценты ширины/высоты/размера ячейки сетки, работает ТОЛЬКО внутри `Grid`
  * `auto` - авто определение на основе контента, пока что работает только в `Label`
  * **На заметку**: можно добавить к любому правилу кроме `auto` префикс `c` в названии, например `cvw`, этот префикс означает что размер будет вычислен не из начального а из текущего размера

**Анимации:**
  * Всего есть 4 вида анимаций:
  1. `Vector2Animation`: векторная анимация
  2. `FloatAnimation`: числовая анимация
  3. `ColorAnimation`: цветовая анимация
  4. `QueueAnimation`: состоит из неограниченного количества анимаций одного типа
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
<br>

<p align="left">
  <img src="assets/RU/separator_installation.png" alt="Style banner" width="600" />
</p>

---

## Зависимости:
  **`Python >= 3.12`**
  * Для Сборки:
    * `setuptools`
    * `Cython`
    * `numpy`
  * Для Запуска:
    * `numpy`
  * Дополнительные библиотеки:
    * `pygame-ce`
    * `raylib`
    * `pyyaml`
 ## Установка через pip
 ```bash
 pip install "nevu-ui[all]"
 ```

<br>

<p align="left">
  <img src="assets/RU/separator_status.png" alt="Style banner" width="600" />
</p>

---

### Список доступных элементов

### **Макеты**

*   `Grid` - базовая сетка
*   `Row`
*   `Column`
*   `Scroll` - прокручивается при переполнении
*   `HScroll`
*   `VScroll`
*   `Stack` - расширяется при добавлении предметов
*   `HStack`
*   `VStack`
*   `Flex` - адаптивный макет
*   `HFlex`
*   `VFlex`
*   `CheckBoxGroup`

### **Виджеты**

*   `Widget`
*   `Button`
*   `Label`
*   `Input`
*   `EmptyWidget`
*   `Tooltip`
*   `ProgressBar`
*   `SliderBar`
*   `ElementSwitcher`
*   `RectCheckBox`
*   `Switch`

### **Доступные бэкенды**

*   `Pygame-ce`
*   `RayLib`

## Бэкенд эксклюзивы

* `Эффект волны при клике` - **Raylib эксклюзив**

<br>

<p align="left">
  <img src="assets/RU/separator_license.png" alt="Style banner" width="600" />
</p>

---

### Nevu UI распространяется под лицензией MIT

<br>

<p align="left">
  <img src="assets/RU/separator_bugs.png" alt="Style banner" width="600" />
</p>

---

### Если вы нашли баг, то пожалуйста, сообщите о нем в [Issues](https://github.com/GolemBebrov/nevu-ui/issues)
<br>

<p align="left">
  <img src="assets/RU/separator_add_info.png" alt="Style banner" width="600" />
</p>

---


### **Почта:** bebrovgolem@gmail.com
### **Создатель:** GolemBebrov / ГолемБебров
