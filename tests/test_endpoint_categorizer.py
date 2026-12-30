"""Tests for ``hackingBuddyGPT.utils.web_api.endpoint_categorizer``.

``categorize_by_structure`` groups REST endpoint paths into structural buckets by
path-segment count; it is shared by the documentation use-case, the OpenAPI parser
and the response handler. It previously had no test coverage.
"""

from hackingBuddyGPT.utils.web_api.endpoint_categorizer import (
    categorize_by_structure,
    categorize_endpoints_with_query,
)


def test_single_segment_is_root_level():
    r = categorize_by_structure(["/users"])
    assert r["root_level"] == ["/users"]


def test_two_segments_with_id_is_instance_level():
    r = categorize_by_structure(["/users/{id}"])
    assert r["instance_level"] == ["/users/{id}"]
    assert r["subresource"] == []


def test_two_segments_without_id_is_subresource():
    r = categorize_by_structure(["/users/posts"])
    assert r["subresource"] == ["/users/posts"]
    assert r["instance_level"] == []


def test_three_segments_with_id_is_related_resource():
    r = categorize_by_structure(["/users/{id}/posts"])
    assert r["related_resource"] == ["/users/{id}/posts"]


def test_three_segments_without_id_is_multi_level():
    r = categorize_by_structure(["/a/b/c"])
    assert r["multi_level_resource"] == ["/a/b/c"]


def test_deeply_nested_is_multi_level():
    r = categorize_by_structure(["/a/b/c/d/e"])
    assert r["multi_level_resource"] == ["/a/b/c/d/e"]


def test_root_path_is_root_level_not_multi_level():
    # "/" has no path segments; it is the API root, so it must land in root_level,
    # not be misfiled as a multi-level resource.
    r = categorize_by_structure(["/"])
    assert r["root_level"] == ["/"]
    assert r["multi_level_resource"] == []


def test_custom_id_token():
    r = categorize_by_structure(["/users/42"], id_token="42")
    assert r["instance_level"] == ["/users/42"]
    assert r["subresource"] == []


def test_empty_input_returns_all_empty_buckets():
    r = categorize_by_structure([])
    assert set(r) == {
        "root_level",
        "instance_level",
        "subresource",
        "related_resource",
        "multi_level_resource",
    }
    assert all(bucket == [] for bucket in r.values())


def test_mixed_batch_is_split_correctly():
    endpoints = [
        "/users",
        "/",
        "/users/{id}",
        "/users/posts",
        "/users/{id}/comments",
        "/a/b/c",
    ]
    r = categorize_by_structure(endpoints)
    assert "/users" in r["root_level"]
    assert "/" in r["root_level"]
    assert r["instance_level"] == ["/users/{id}"]
    assert r["subresource"] == ["/users/posts"]
    assert r["related_resource"] == ["/users/{id}/comments"]
    assert r["multi_level_resource"] == ["/a/b/c"]


def test_categorize_endpoints_with_query_shape():
    query = {"q1": "v1", "q2": "v2"}
    r = categorize_endpoints_with_query(["/users", "/users/{id}"], query)
    assert r["root_level"] == ["/users"]
    assert r["instance_level"] == ["/users/{id}"]
    assert list(r["query"]) == ["v1", "v2"]
    # this shape uses the hyphenated spelling of the multi-level key
    assert "multi-level_resource" in r
