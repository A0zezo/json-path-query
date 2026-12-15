# json-path-query

A small JSONPath: child keys, indexes including negative ones, wildcards and recursive descent.
The path is parsed into tokens once, so the same query can run over many documents.

## Layout

```
jsonpath/query.py    parse, query, first, JsonPathError
tests/test_query.py  9 tests: keys, indexes, wildcards, descent, errors, reuse
demo.py             the runs whose output is below
```

## Run it

```
pip install -r requirements.txt
python demo.py
python -m pytest -q
```

## Real output

`python demo.py`:

```
path                          matches  values
$.store.name                        1  ["corner shop"]
$.store.books[0].title              1  ["Learning Python"]
$.store.books[-1].price             1  [61.5]
$.store.books[*].title              3  ["Learning Python", "Data Pipelines", "Vector Search"]
$..name                             3  ["corner shop", "Sara", "Ahmed"]
$..tags                             3  [["search"], ["data", "python"], ["python", "beginner"]]
$.store.books[*].tags[*]            5  ["python", "beginner", "data", "python", "search"]
$.store.missing                     0  []

the parsed tokens for two of them
  $.store.books[*].title  [('key', 'store'), ('key', 'books'), ('wildcard', None), ('key', 'title')]
  $..name                 [('descend', 'name')]

errors are explicit
  'store': a path must start with $
  '$.store[': unclosed '['
  '$.store[price]': unsupported selector [price]

5,000 items: wildcard path returned 5000 values in 0.5 ms; recursive descent returned 10000 in 4.2 ms
100 reuses of a pre-parsed path: 38 ms total
```

`python -m pytest -q`:

```
9 passed in 0.01s
```

## What the numbers say

- The eight demo paths return what a reader expects: one value for a key path, three book titles for
  the wildcard, five tag values for the nested wildcard, three names for the recursive descent, and an
  empty list for a missing key rather than an error.
- Parsed tokens are readable: `$.store.books[*].title` becomes four tokens, and `$..name` becomes a
  single descend token.
- Bad paths fail loudly: a missing `$`, an unclosed bracket and an unsupported selector each raise
  `JsonPathError` with the position or selector in the message.
- On a 5,000-item document a wildcard path returns 5,000 values in 0.5 ms and recursive descent
  returns 10,000 in 4.2 ms. Reusing a parsed path for 100 queries takes 38 ms, so parsing is a small
  but avoidable cost.

## Limits

- No filters (`[?(@.price < 10)]`), no slices, no unions, no functions, no parent or current-node
  operators. This is the part of JSONPath people use most, not the whole language.
- Recursive descent visits the whole subtree with a stack, so it is linear in document size whatever
  the path.
- Ordering of recursive results follows the traversal, which for dicts means insertion order of the
  Python object, not a canonical document order.
- No streaming: the document must already be parsed.
