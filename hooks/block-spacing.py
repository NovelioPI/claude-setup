"""Report a block with no blank line before or after it.

Usage: python3 block-spacing.py <file.py>
Prints one finding per line as `path:line: message`. Prints nothing for a file
that does not parse, because ruff already reports the syntax error.
"""

import ast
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


def find_missing_blank_lines(source: str) -> list[int]:
    lines = source.splitlines()
    missing = []

    for node in ast.walk(ast.parse(source)):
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


if __name__ == "__main__":
    path = sys.argv[1]

    with open(path, encoding="utf-8") as source_file:
        source = source_file.read()

    try:
        missing = find_missing_blank_lines(source)
    except SyntaxError:
        sys.exit(0)

    for line_number in missing:
        print(
            f"{path}:{line_number}: add a blank line before this line, at the edge of a block"
        )
