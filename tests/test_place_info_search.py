from unittest.mock import Mock

import pytest

import utils.place_info_search as place_info_search


@pytest.mark.parametrize(
    ("method", "expected_query"),
    [
        ("google_search_attractions", "top attractive places in and around Pune"),
        (
            "google_search_restaurants",
            "what are the top 10 restaurants and eateries in and around Pune?",
        ),
        ("google_search_activity", "Activities in and around Pune"),
        (
            "google_search_transportation",
            "What are the different modes of transportations available in Pune",
        ),
    ],
)
def test_google_place_queries(method, expected_query, monkeypatch):
    class FakeWrapper:
        def __init__(self, gplaces_api_key):
            assert gplaces_api_key == "places-key"

    fake_tool = Mock()
    fake_tool.run.return_value = "Google results"

    class FakeGooglePlacesTool:
        def __init__(self, api_wrapper):
            assert isinstance(api_wrapper, FakeWrapper)

        def run(self, query):
            return fake_tool.run(query)

    monkeypatch.setattr(place_info_search, "_GOOGLE_PLACES_IMPORT_ERROR", None)
    monkeypatch.setattr(place_info_search, "GooglePlacesAPIWrapper", FakeWrapper)
    monkeypatch.setattr(place_info_search, "GooglePlacesTool", FakeGooglePlacesTool)

    result = getattr(place_info_search.GooglePlaceSearchTool("places-key"), method)("Pune")

    assert result == "Google results"
    fake_tool.run.assert_called_once_with(expected_query)


def test_google_place_tool_handles_missing_key(monkeypatch):
    monkeypatch.setattr(place_info_search, "_GOOGLE_PLACES_IMPORT_ERROR", None)

    tool = place_info_search.GooglePlaceSearchTool("")

    with pytest.raises(RuntimeError, match="GPLACES_API_KEY is not configured"):
        tool.google_search_attractions("Pune")


def test_google_place_tool_handles_import_failure(monkeypatch):
    monkeypatch.setattr(
        place_info_search,
        "_GOOGLE_PLACES_IMPORT_ERROR",
        ImportError("grpc unavailable"),
    )

    tool = place_info_search.GooglePlaceSearchTool("places-key")

    with pytest.raises(RuntimeError, match="Google Places is unavailable"):
        tool.google_search_attractions("Pune")


@pytest.mark.parametrize(
    ("method", "query"),
    [
        ("tavily_search_attractions", "top attractive places in and around Pune"),
        (
            "tavily_search_restaurants",
            "what are the top 10 restaurants and eateries in and around Pune.",
        ),
        ("tavily_search_activity", "activities in and around Pune"),
        (
            "tavily_search_transportation",
            "What are the different modes of transportations available in Pune",
        ),
    ],
)
def test_tavily_returns_answer_from_result(method, query, monkeypatch):
    fake_search = Mock()
    fake_search.invoke.return_value = {"answer": "Tavily answer", "results": []}
    constructor = Mock(return_value=fake_search)
    monkeypatch.setattr(place_info_search, "TavilySearch", constructor)

    result = getattr(place_info_search.TavilyPlaceSearchTool(), method)("Pune")

    assert result == "Tavily answer"
    constructor.assert_called_once_with(topic="general", include_answer="advanced")
    fake_search.invoke.assert_called_once_with({"query": query})


def test_tavily_returns_raw_result_when_answer_missing(monkeypatch):
    fake_search = Mock()
    fake_search.invoke.return_value = {"results": ["a result"]}
    monkeypatch.setattr(place_info_search, "TavilySearch", Mock(return_value=fake_search))

    result = place_info_search.TavilyPlaceSearchTool().tavily_search_attractions("Pune")

    assert result == {"results": ["a result"]}
