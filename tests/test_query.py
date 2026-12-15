import pytest

from jsonpath import JsonPathError, parse, query
from jsonpath.query import first

DOC = {
    "store": {
        "books": [
            {"title": "A", "price": 10, "tags": ["x", "y"]},
            {"title": "B", "price": 20, "tags": ["y"]},
        ],
        "owner": {"name": "Ahmed", "address": {"city": "Alexandria"}},
    },
    "version": 2,
}


def test_child_keys():
    assert query(DOC, "$.store.owner.name") == ["Ahmed"]
    assert query(DOC, "$.version") == [2]


def test_index_and_negative_index():
    assert query(DOC, "$.store.books[0].title") == ["A"]
    assert query(DOC, "$.store.books[-1].title") == ["B"]
    assert query(DOC, "$.store.books[5]") == []


def test_wildcard_over_lists_and_objects():
    assert query(DOC, "$.store.books[*].title") == ["A", "B"]
    owner_values = query(DOC, "$.store.owner[*]")
    assert len(owner_values) == 2 and "Ahmed" in owner_values


def test_bracket_key_syntax():
    assert query(DOC, "$['store']['owner']['name']") == ["Ahmed"]


def test_recursive_descent():
    assert sorted(query(DOC, "$..name")) == ["Ahmed"]
    assert sorted(query(DOC, "$..title")) == ["A", "B"]
    assert query(DOC, "$..city") == ["Alexandria"]


def test_missing_paths_return_empty():
    assert query(DOC, "$.nope") == []
    assert query(DOC, "$.store.books[0].missing") == []
    assert first(DOC, "$.nope", "fallback") == "fallback"


def test_scalars_have_no_children():
    assert query(DOC, "$.version[*]") == []
    assert query(DOC, "$.version.child") == []


def test_parsing_errors():
    for bad in ("store", "$.", "$.store[", "$.store[foo]", "$.store..", "$-"):
        with pytest.raises(JsonPathError):
            parse(bad)
    with pytest.raises(TypeError):
        parse(5)


def test_parsed_path_can_be_reused():
    tokens = parse("$.store.books[*].price")
    assert query(DOC, tokens) == [10, 20]
    assert query({"store": {"books": [{"price": 3}]}}, tokens) == [3]
