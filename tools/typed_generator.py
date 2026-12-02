# TYPED GENERATOR V1.0.0
# IT IS NEEDED FOR GENERATING _Typed[class name] with preinstalled typehints

import argparse
import pathlib as pl

parser = argparse.ArgumentParser(description="TYPED Generator")

parser.add_argument("input_file", type=pl.Path, help="File from will be generated _Typed class.")
parser.add_argument("-n", "--name", type=str, default="None", help="Overrides default name with given.")

group = parser.add_mutually_exclusive_group()
group.add_argument("--output_dir", type=pl.Path, default="./", help="Result file directory path.")
group.add_argument("-i", "--inplace", action="store_true", help="Places _Typed file near original file.")

args = parser.parse_args()

input_file: pl.Path = args.input_file
output: pl.Path = args.output_dir
name: str | None = args.name

if input_file.suffix != ".py":
    raise ValueError("Input file must be .py")

if not input_file.exists():
    raise ValueError(f"File at path {input_file.resolve()} does not exist.")

file_content = input_file.read_text()
lines = file_content.splitlines()
comments = [(i, line) for i, line in enumerate(lines) if line.strip().startswith("#")]
start_comments = [i for i, line in comments if line.strip().removeprefix("#").strip() == "TypedGen: START"]
end_comments = [i for i, line in comments if line.strip().removeprefix("#").strip() == "TypedGen: END"]
if len(start_comments) != 1:
    raise ValueError("START must be set ONCE")
if len(end_comments) != 1:
    raise ValueError("END must be set ONCE")

start_comment = start_comments[0]
end_comment = end_comments[0]

if end_comment < start_comment:
    raise ValueError("END cannot be set before START")

TEMPLATE = """#GENERATED WITH TYPED_GENERATOR
from typing import TypedDict
{imports}

{before}

class _{name_dict}Params(TypedDict, total=False):
{params}

class _Typed{name_class}:
    #===PARAMS===
{attrs}
    #===PARAMS===

__all__ = ["_{name_dict}Params", "_Typed{name_class}"]
"""

code_lines = lines[start_comment+1:end_comment]

group = "KWARGS"

data = {}

for line in code_lines:
    if line == "": continue
    if line.startswith("#"):
        group = line.removeprefix("#").strip()
        continue
    data_list = data.setdefault(group, [])
    data_list.append(line)

hints_lines: list = data.get("HINTS", [])
hints_lines_original = ["    " + it for it in hints_lines]
WDO = False

flags = data.get("HINTFLAGS", [])
for flag in flags:
    flag: str = flag.removeprefix('"').removesuffix("'").removeprefix("'").removesuffix('"')
    flag = flag.strip()
    if flag.startswith("WDO"):
        WDO = True
        _, _, wrapper = flag.partition(" ")
        if wrapper:
            for i in range(len(hints_lines)):
                line: str = hints_lines[i]
                first, _, second = line.partition(":")
                hints_lines[i] = f"{first.strip()}: {wrapper.strip()}[{second.strip()}]"

hints_lines = ["    " + it for it in hints_lines]
name: str = data.get("NAME", ["Undefined"])[0]
name = name.removeprefix('"').removesuffix("'").removeprefix("'").removesuffix('"')
attrs = hints_lines if not WDO else hints_lines_original
result = TEMPLATE.format(
    name_dict=name,
    name_class=name,
    imports="\n".join(data.get("IMPORTS", [])),
    before="\n".join(data.get("BEFORE", [])),

    params="\n".join(hints_lines),
    attrs="\n".join(attrs),

)

output_name = f"_{input_file.stem}_typed.py"

inplace: bool = args.inplace
if inplace:
    output_path = input_file.parent / output_name

else:
    output_path = output / output_name

output_path.write_text(result)
