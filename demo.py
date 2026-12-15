"""A JSONPath subset over a realistic document, with the tokens it parsed."""
import json
import time

from jsonpath import JsonPathError, parse, query

document = {
    "store": {
        "name": "corner shop",
        "books": [
            {"title": "Learning Python", "price": 39.9, "tags": ["python", "beginner"]},
            {"title": "Data Pipelines", "price": 54.0, "tags": ["data", "python"]},
            {"title": "Vector Search", "price": 61.5, "tags": ["search"]},
        ],
        "staff": [{"name": "Ahmed", "role": "owner"}, {"name": "Sara", "role": "clerk"}],
    },
    "version": 3,
}

paths = [
    "$.store.name",
    "$.store.books[0].title",
    "$.store.books[-1].price",
    "$.store.books[*].title",
    "$..name",
    "$..tags",
    "$.store.books[*].tags[*]",
    "$.store.missing",
]
print(f"{'path':<28}{'matches':>9}  values")
for path in paths:
    matches = query(document, path)
    shown = json.dumps(matches)[:58]
    print(f"{path:<28}{len(matches):>9}  {shown}")

print()
print("the parsed tokens for two of them")
for path in ("$.store.books[*].title", "$..name"):
    print(f"  {path:<24}{parse(path)}")

print()
print("errors are explicit")
for bad in ("store", "$.store[", "$.store[price]"):
    try:
        parse(bad)
        print(f"  {bad!r}: parsed, which is wrong")
    except JsonPathError as exc:
        print(f"  {bad!r}: {exc}")

print()
big = {"items": [{"id": i, "meta": {"tags": [f"t{i % 7}", "x"]}} for i in range(5000)]}
t0 = time.perf_counter()
ids = query(big, "$.items[*].id")
plain_ms = (time.perf_counter() - t0) * 1000
t0 = time.perf_counter()
tags = query(big, "$..tags[*]")
recursive_ms = (time.perf_counter() - t0) * 1000
print(f"5,000 items: wildcard path returned {len(ids)} values in {plain_ms:.1f} ms; "
      f"recursive descent returned {len(tags)} in {recursive_ms:.1f} ms")

tokens = parse("$.items[*].id")
t0 = time.perf_counter()
for _ in range(100):
    query(big, tokens)
print(f"100 reuses of a pre-parsed path: {(time.perf_counter() - t0) * 1000:.0f} ms total")
