"""A small JSONPath: child keys, indexes, wildcards and recursive descent.

Supported: `$` for the root, `.key`, `['key']`, `[0]`, `[*]`, `..key` for recursive descent.
No filters, no slices, no functions. The parser produces a token list once, so a query can be
reused across documents.
"""
from __future__ import annotations


class JsonPathError(ValueError):
    pass


def parse(path: str):
    if not isinstance(path, str):
        raise TypeError("path must be a string")
    if not path.startswith("$"):
        raise JsonPathError("a path must start with $")
    tokens = []
    i = 1
    while i < len(path):
        char = path[i]
        if char == ".":
            i += 1
            recursive = False
            if i < len(path) and path[i] == ".":
                recursive = True
                i += 1
            start = i
            while i < len(path) and (path[i].isalnum() or path[i] == "_"):
                i += 1
            if start == i:
                raise JsonPathError(f"expected a key after '.' at position {start}")
            tokens.append(("descend" if recursive else "key", path[start:i]))
        elif char == "[":
            end = path.find("]", i)
            if end == -1:
                raise JsonPathError("unclosed '['")
            inner = path[i + 1:end].strip()
            if inner == "*":
                tokens.append(("wildcard", None))
            elif inner.lstrip("-").isdigit() and inner != "-":
                tokens.append(("index", int(inner)))
            elif len(inner) >= 2 and inner[0] in "'\"" and inner[-1] == inner[0]:
                tokens.append(("key", inner[1:-1]))
            else:
                raise JsonPathError(f"unsupported selector [{inner}]")
            i = end + 1
        else:
            raise JsonPathError(f"unexpected character {char!r} at position {i}")
    return tokens


def _children(value):
    if isinstance(value, dict):
        return list(value.values())
    if isinstance(value, list):
        return list(value)
    return []


def _descend(value, key: str):
    found = []
    stack = [value]
    while stack:
        current = stack.pop()
        if isinstance(current, dict):
            for name, child in current.items():
                if name == key:
                    found.append(child)
                stack.append(child)
        elif isinstance(current, list):
            stack.extend(current)
    return found


def query(document, path):
    """All values matching the path, in document order where the structure allows it."""
    tokens = parse(path) if isinstance(path, str) else path
    current = [document]
    for kind, argument in tokens:
        matches = []
        for value in current:
            if kind == "key":
                if isinstance(value, dict) and argument in value:
                    matches.append(value[argument])
            elif kind == "index":
                if isinstance(value, list) and -len(value) <= argument < len(value):
                    matches.append(value[argument])
            elif kind == "wildcard":
                matches.extend(_children(value))
            elif kind == "descend":
                matches.extend(_descend(value, argument))
        current = matches
        if not current:
            return []
    return current


def first(document, path, default=None):
    matches = query(document, path)
    return matches[0] if matches else default
