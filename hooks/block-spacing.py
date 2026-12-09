"""Report a block with no blank line before or after it.

Usage: python3 block-spacing.py <file.py or file.ipynb>
Prints one finding per line as `path:line: message`, or `path:cell N:line: message`
for a notebook, the form ruff uses. Prints nothing for code that does not parse,
because ruff already reports the syntax error.
"""

import ast
import json
import sys

BLOCK_NAMES = (
    "If",
    "For",
    "AsyncFor",
    "While",
    "With",
    "AsyncWith",
    "Try",
    "TryStar",
    "Match",
)
BLOCK_TYPES = tuple(getattr(ast, name) for name in BLOCK_NAMES if hasattr(ast, name))
STATEMENT_LIST_FIELDS = ("body", "orelse", "finalbody")
IPYTHON_PREFIXES = ("%", "!")
MESSAGE = "add a blank line before this line, at the edge of a block"


def find_missing_blank_lines(source: str) -> list[int]:
    try:
        tree = ast.parse(source)
    except SyntaxError:
        return []

    lines = source.splitlines()
    missing = []

    for node in ast.walk(tree):
        for field in STATEMENT_LIST_FIELDS:
            statements = getattr(node, field, None)

            if not isinstance(statements, list):
                continue

            for previous, current in zip(statements, statements[1:]):
                if not isinstance(previous, BLOCK_TYPES) and not isinstance(
                    current, BLOCK_TYPES
                ):
                    continue

                # Lines between the two statements hold only comments and blanks;
                # a comment above a block belongs to it, so any blank line counts.
                between = lines[previous.end_lineno : current.lineno - 1]

                if not any(not line.strip() for line in between):
                    missing.append(current.lineno)

    return sorted(missing)


def notebook_code_cells(notebook_text: str) -> list[tuple[int, str]]:
    """Return the number, counted from 1 over all cells, and the code of each code cell.

    A magic or shell line becomes `pass` at the same indent, so the cell still
    parses and keeps its line numbers.
    """
    cells = []

    for number, cell in enumerate(json.loads(notebook_text)["cells"], start=1):
        if cell["cell_type"] != "code":
            continue

        source = cell["source"]

        if isinstance(source, list):
            source = "".join(source)

        lines = []

        for line in source.splitlines():
            code = line.lstrip()
            indent = line[: len(line) - len(code)]
            lines.append(indent + "pass" if code.startswith(IPYTHON_PREFIXES) else line)

        cells.append((number, "\n".join(lines)))

    return cells


if __name__ == "__main__":
    path = sys.argv[1]

    with open(path, encoding="utf-8") as source_file:
        text = source_file.read()

    if path.endswith(".ipynb"):
        for cell_number, code in notebook_code_cells(text):
            for line_number in find_missing_blank_lines(code):
                print(f"{path}:cell {cell_number}:{line_number}: {MESSAGE}")
    else:
        for line_number in find_missing_blank_lines(text):
            print(f"{path}:{line_number}: {MESSAGE}")
