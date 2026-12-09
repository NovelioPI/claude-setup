---
paths:
  - "**/*.{py,pyi,ipynb}"
---

## Python conventions

These rules cover how Python code is shaped and laid out. Names follow `naming-conventions.md`; comments follow `comments-conventions.md`.

A notebook is for one-time analysis, so its code stays simple. A line that starts with *Notebook* says what changes for a notebook.

### Functions

- A function has no line limit and no argument limit, because a split made only to meet a limit makes the reader jump between functions to follow one flow. A long function that reads top to bottom is fine.
- Split a function when the split makes it easier to read, as in rule 3 of `comments-conventions.md`: a part with its own job and a name that lets the reader skip its body, such as `validate_invoice_payload`.
- Do not group arguments into an object only to shorten a signature, because the call site then hides what the function needs.

*Notebook:* write the steps at the top level of a cell. Add a function only when several cells repeat a step, because code that runs once does not need a name.

### Blank lines

Put a blank line before and after each block (`if`, `for`, `while`, `with`, `try`, `match`), and between the steps of a function, because the blank lines show where one step ends. Do not put a blank line right after the line that opens a block, or before `return` when the line above is part of the same step.

```python
def load_orders(path: Path) -> list[Order]:
    rows = read_csv(path)

    orders = []
    for row in rows:
        if row["status"] == "void":
            continue

        orders.append(parse_order(row))

    return orders
```

### Private functions

Put a private function that only one class uses inside that class, as a `@staticmethod` when it does not use `self`, because its place then shows who owns it and it moves with the class. Keep a private function at module level only when more than one class or module-level function uses it.

*Notebook:* does not apply, because a notebook has no classes.

```python
class InvoiceExporter:
    def export(self, invoices: list[Invoice]) -> str:
        rows = [self._format_row(invoice) for invoice in invoices]
        return "\n".join(rows)

    @staticmethod
    def _format_row(invoice: Invoice) -> str:
        return f"{invoice.id},{invoice.total:.2f}"
```

### Dataclasses

Use a dataclass only when the fields travel together through several functions or modules, or the object has methods, because then the name and the fields help the reader. For a value that one function returns to one caller, use a type hint such as `tuple[str, str]` or `dict[str, float]`, because a dataclass there adds a type to read and gives the reader nothing new.

*Notebook:* do not write a class or dataclass. Keep data in a DataFrame, dict, or tuple, because notebook code runs once and a type is never reused.

Bad:

```python
@dataclass
class NameParts:
    first: str
    last: str


def split_name(full_name: str) -> NameParts:
    first, last = full_name.split(" ", 1)
    return NameParts(first, last)
```

Good:

```python
def split_name(full_name: str) -> tuple[str, str]:
    first, last = full_name.split(" ", 1)
    return first, last
```

### Order in a file

Order a file so it reads from the top down, because a reader starts at the top and should meet a name before the code that uses it.

1. Module docstring, then imports.
2. Constants.
3. Types the module uses: type aliases, enums, dataclasses, `TypedDict`s. Put them here, not at the end, because the code below reads them.
4. Public classes and functions, the most important first.
5. Private module-level functions that several of the above share, in the order they are first called.
6. `if __name__ == "__main__":` last. (opsional, if any)

Order a class the same way: class attributes, `__init__`, other dunder methods, public methods, then private methods in the order they are first called.

Put new code next to the code that uses it, not at the end of the file, because the end of the file is the place a reader looks last. A new helper for one class goes inside that class; a new type goes with the other types.

*Notebook:* put imports and constants in the first cell, then the cells in the order they run. Define a function in the cell before its first use, because the reader follows the cells from the top.
