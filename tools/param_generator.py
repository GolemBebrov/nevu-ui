from dataclasses import dataclass

from nevu_ui import BaseLayout, Button, CheckBox, Column, ElementSwitcher, Flex, Grid, Input, Menu, NevuObject, ProgressBar, Row, Scroll, Slider, Stack, Switch, Widget, Window
import types
from collections.abc import Callable
from typing import Any, Union, get_args, get_origin
from nevu_ui.components.widgets.label import Label
from collections import defaultdict
import nevu_ui.utils.keys as keys_mod
import pathlib as pl
keys_mod._keys = defaultdict(int)

def rebind_super(func, new_class: type):
    freevars = func.__code__.co_freevars
    if "__class__" not in freevars or not func.__closure__:
        return func
    new_closure = tuple(
        types.CellType(new_class) if name == "__class__" else cell
        for name, cell in zip(freevars, func.__closure__)
    )
    new_func = types.FunctionType(
        func.__code__,
        func.__globals__,
        func.__name__,
        func.__defaults__,
        new_closure,
    )
    new_func.__kwdefaults__ = func.__kwdefaults__
    return new_func

def format_type(tp: Any) -> str:
    if isinstance(tp, str):
        return tp
    if tp is Any:
        return "Any"
    if tp is type(None):
        return "None"
    if tp is Ellipsis:
        return "..."

    if isinstance(tp, tuple):
        parts = [format_type(t) for t in tp]
        return " | ".join(dict.fromkeys(parts))

    origin = get_origin(tp)
    if origin is Union or origin is types.UnionType:
        parts = [format_type(t) for t in get_args(tp)]
        return " | ".join(dict.fromkeys(parts))

    if origin is not None:
        args = get_args(tp)
        if not args:
            return origin.__name__
        if origin is Callable and len(args) == 2 and isinstance(args[0], list):
            params = ", ".join(format_type(a) for a in args[0])
            ret = format_type(args[1])
            return f"{origin.__name__}[[{params}], {ret}]"
        formatted_args = ", ".join(format_type(a) for a in args)
        return f"{origin.__name__}[{formatted_args}]"

    if isinstance(tp, list):
        return f"[{', '.join(format_type(t) for t in tp)}]"

    return getattr(tp, "__name__", None) or getattr(tp, "_name", str(tp))

all_types = set()

all_data = {}
blocked = set()
@dataclass
class ParamData:
    supported_types: str = "Any"
    length: int = 0
    attr_type: type | None = None

@dataclass
class LinkData:
    name: str
    length: int = 0

class WrapperParent():
    def _add_params(self):
        ...

class Wrapper(WrapperParent):
    def __init__(self, cls_to_wrap: type):
        self.name = cls_to_wrap.__name__
        self.parent_name = cls_to_wrap.__base__.__name__
        if self.parent_name == "NevuCobject":
            self.parent_name = None

        all_data.setdefault((self.name, self.parent_name), {})

        add_params = cls_to_wrap.__dict__.get("_add_params")
        if add_params is not None:
            rebind_super(add_params, Wrapper)(self)

    def __getattr__(self, name: str):
        return None

    def _param_meta_require(self, *types: type):
        str_types = [f"from {type.__module__} import {type.__name__}" for type in types]
        for type in str_types:
            all_types.add(type)


    def _add_param_link(self, link_name: str, name: str, *, length: int = 0):
        self_data = all_data.setdefault((self.name, self.parent_name), {})
        self_data[link_name] = LinkData(
            name,
            length
        )

    def _add_param(
        self,
        name: str,
        supported_types,
        default,
        getter = None,
        setter = None,
        layer=1,
        *,
        attr_type = None,
        length: int = 0,
    ):
        self_data = all_data.setdefault((self.name, self.parent_name), {})
        self_data[name] = ParamData(
            format_type(supported_types),
            length,
            attr_type,
        )
    def _change_param_default(self, name: str, default: Any): ...
    def _change_param_name(self, name: str, new_name: str): ...
    def _block_param(self, name: str):
        blocked.add(name)

DICT_TEMPLATE = "class _{name}Kwargs{type}({parent_name}{type}, total=False):"
DICT_TEMPLATE_NOTYPE = "class _{name}Kwargs{type}({parent_name}, total=False):"
STUB_TEMPLATE = "class {name}Kwargs{type}(_{name}Kwargs{base}, _{name}Kwargs{type}): ..."
ALL_TEMPLATE = "class {name}Kwargs({name}KwargsShort, {name}KwargsLong): ..."

def generate_typed_dict(name: str, parent_name: str | None, item: dict[str, ParamData | LinkData]):
    correct_parent_name = f"_{parent_name}Kwargs" if parent_name is not None else "TypedDict"
    no_parent = parent_name is None
    def format(type: str):
        if no_parent:
            return DICT_TEMPLATE_NOTYPE.format(name=name, parent_name=correct_parent_name, type=type)
        return DICT_TEMPLATE.format(name=name, parent_name=correct_parent_name, type=type)
    def stub(type: str):
        return STUB_TEMPLATE.format(name=name, base="Base", type=type)

    base_class = format("Base")
    short_class = format("Short")
    long_class = format("Long")
    short_full_class = stub("Short")
    long_full_class = stub("Long")
    all_class = ALL_TEMPLATE.format(name=name)

    has_long = any(it.length == 1 for it in item.values())
    has_base = any(it.length == 0 for it in item.values())
    has_short = any(it.length == -1 for it in item.values())
    if not has_long:
        long_class += " ..."
    if not has_base:
        base_class += " ..."
    if not has_short:
        short_class += " ..."
    for itname, itvalue in item.items():
        if isinstance(itvalue, LinkData):
            linked_value = item[itvalue.name]
            result = f"\n    {itname}: {linked_value.supported_types}"
        elif itname not in blocked:
            result = f"\n    {itname}: {itvalue.supported_types}"
        else: continue
        if itvalue.length == 0:
            base_class += result
        elif itvalue.length == 1:
            long_class += result
        elif itvalue.length == -1:
            short_class += result

    nl = "\n\n"
    footer = f"#{name}"

    return footer + "\n" + base_class + nl + short_class + nl + long_class + nl + short_full_class + nl + long_full_class + nl + all_class

def generate_typed_class(name: str, item: dict[str, ParamData | LinkData]):
    result = f"class _Typed{name}:"
    if len(item) == 0:
        return result + " ..."
    for name, value in item.items():
        if isinstance(value, LinkData): continue
        result += f"\n    {name}: {format_type(value.attr_type) if value.attr_type is not None else value.supported_types}"
    return result

def generate_result():
    typed_classes = []
    typed_dicts = []
    for name, value in all_data.items():
        tclass = generate_typed_class(name[0], value)
        if tclass:
            typed_classes.append(tclass)
        typed_dicts.append(generate_typed_dict(name[0], name[1], value))

    result = "#GENERATED FILE! DO NOT CHANGE IT MANUALLY.\nfrom __future__ import annotations\nfrom typing import Any, TypedDict, TYPE_CHECKING\nif TYPE_CHECKING:\n    "
    result += "\n    ".join(sorted(all_types))
    result += "\n\n" + "\n\n".join(typed_dicts)
    result += "\n\n" + "\n\n".join(typed_classes)
    return result


if __name__ == "__main__":
    #window = Window((1,1))
    items = [
        NevuObject,
        Widget,
        Label,
        Button,
        CheckBox,
        ElementSwitcher,
        Input,
        ProgressBar,
        Slider,
        Switch,
        BaseLayout,
        Grid,
        Stack,
        Scroll,
        Menu,
        Flex
    ]
    default_lines = [
        "size: SizeLike",
        "style: StyleLike"
    ]
    default_kwargs = "class DefaultKwargs( # type: ignore\n    "
    default_kwargs += "\n    ".join([item.__name__ + "Kwargs," for item in items])
    default_kwargs += "\n    total=False\n):\n    " + "\n    ".join(default_lines)
    for it in items:
        wrapper = Wrapper(it)
    result = generate_result() + "\n\n" + default_kwargs
    path = pl.Path("src/nevu_ui/components/_typehints.py")
    path.write_text(result)
    #print("\n".join(sorted(all_types)))
    #print("\n".join([f"{name}: {value.supported_types}" for name, value in all_data["NevuObject"].items()]))
