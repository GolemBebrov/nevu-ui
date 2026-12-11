from __future__ import annotations

from typing import TYPE_CHECKING, Any
from .annotations import VERSION

if TYPE_CHECKING:
    from nevu_ui.components.nevuobject import NevuObject

from nevu_ui.core.state import nevu_state

_format_template_start_method = "NEVU UI v{version} error in method: '{method_name}'.\nCause: {message}.\n"
_format_template_start_rendering = "NEVU UI v{version} Renderering Error in method: '{method_name}'.\nSelected Backend: {backend}.\nCause: {message}.\n"
_format_template_start_base = "NEVU UI v{version} error.\nCause: {message}.\n"
_format_template_info = "Info: {info}.\n"
_format_template_solution = "Possible solution: {solution}.\n"
_format_template_report = "If you believe this is a bug, please report it on 'https://github.com/GolemBebrov/nevu-ui/issues'."

_suggestion_constructor = "Check the traceback to identify which component e.g., Grid, Scroll, Button received the invalid argument in its constructor"
_suggestion_code = "Find the method in your code specified in the traceback, and recheck the arguments passed to it."
_suggestion_full = f"\n     1. If you are using this function in your code:\n       {_suggestion_code}\n     2. If this error occurred internally within nevu-ui:\n       {_suggestion_constructor}"

def _base_format(
    error_text: str,
    info: str | None = None,
    solution: str | None = None,
    method_name: str = "not specified",
) -> str:
    parts = [
        _format_template_start_method.format(
            message=error_text, version=VERSION, method_name=method_name
        )
    ]
    if info:
        parts.append(_format_template_info.format(info=info))

    if solution:
        parts.append(_format_template_solution.format(solution=solution))

    parts.append(f"\n{_format_template_report}\n")
    return "".join(parts)

def format_nverror_renderer(
    error_text: str,
    info: str | None = None,
    solution: str | None = None,
    method_name: str = "not specified",
) -> str:
    backend = nevu_state.window.backend
    parts = [
        _format_template_start_rendering.format(
            message=error_text,
            version=VERSION,
            method_name=method_name,
            backend=backend,
        )
    ]
    if info:
        parts.append(_format_template_info.format(info=info))
    if solution:
        parts.append(_format_template_solution.format(solution=solution))
    parts.append(f"\n{_format_template_report}\n")
    return "".join(parts)

def format_nevuobject_type_error(
    needed_type: str,
    arg_name: str,
    arg: Any,
    object: NevuObject,
    method_name: str = "not specified",
) -> str:
    arg_name = arg_name.strip()
    needed_type = needed_type.strip()
    return _base_format(
        f"argument '{arg_name}' must be {needed_type}",
        f"\n   object where error occurred: {object.__class__.__name__} with {object.get_param('id')}\n   argument '{arg_name}' current value is: {arg} (type: {arg.__class__.__name__})",
        _suggestion_full,
        method_name,
    )

def format_renderer_error(
    cause_message: str,
    method_name: str = "not specified",
    solution: str | None = None,
) -> str:
    solution = solution or _suggestion_constructor
    return format_nverror_renderer(
        cause_message,
        "Internal renderer error",
        solution,
        method_name,
    )

def format_param_engine_error(
    cause_message: str,
    object: NevuObject,
    solution: str | None = None,
    add_info: str | None = None,
) -> str:
    solution = solution or _suggestion_constructor
    parts = [
        _format_template_start_base.format(message=cause_message, version=VERSION)
    ]
    parts.append(_format_template_info.format(info=f"object where error occurred: {object.__class__.__name__} with {object.get_param('id')}") + (add_info or ""))
    if solution:
        parts.append(_format_template_solution.format(solution=_suggestion_full))
    parts.append(f"\n{_format_template_report}\n")
    return "".join(parts)
