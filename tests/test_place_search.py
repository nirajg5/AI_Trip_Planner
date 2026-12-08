from unittest.mock import Mock

import pytest

from tools.place_search_tool import PlaceSearchTool


@pytest.mark.parametrize(
    ("tool_index", "google_method", "tavily_method", "success_text"),
    [
        (0, "google_search_attractions", "tavily_search_attractions", "attractions"),
        (1, "google_search_restaurants", "tavily_search_restaurants", "restaurants"),
        (2, "google_search_activity", "tavily_search_activity", "activities"),
        (3, "google_search_transportation", "tavily_search_transportation", "modes of transportation"),
    ],
)
def test_place_tools_use_google_result(tool_index, google_method, tavily_method, success_text):
    tool = PlaceSearchTool()
    google = Mock()
    tavily = Mock()
    getattr(google, google_method).return_value = "Google result"
    tool.google_places_search = google
    tool.tavily_search = tavily

    result = tool.place_search_tool_list[tool_index].invoke({"place": "Pune"})

    assert success_text in result
    assert "Google result" in result
    getattr(tavily, tavily_method).assert_not_called()


@pytest.mark.parametrize(
    ("tool_index", "google_method", "tavily_method"),
    [
        (0, "google_search_attractions", "tavily_search_attractions"),
        (1, "google_search_restaurants", "tavily_search_restaurants"),
        (2, "google_search_activity", "tavily_search_activity"),
        (3, "google_search_transportation", "tavily_search_transportation"),
    ],
)
@pytest.mark.parametrize("google_result", [None, ""])
def test_place_tools_fall_back_when_google_returns_empty(
    tool_index, google_method, tavily_method, google_result
):
    tool = PlaceSearchTool()
    google = Mock()
    tavily = Mock()
    getattr(google, google_method).return_value = google_result
    getattr(tavily, tavily_method).return_value = "Tavily result"
    tool.google_places_search = google
    tool.tavily_search = tavily

    result = tool.place_search_tool_list[tool_index].invoke({"place": "Pune"})

    assert "Tavily result" in result
    getattr(tavily, tavily_method).assert_called_once_with("Pune")


@pytest.mark.parametrize(
    ("tool_index", "google_method", "tavily_method"),
    [
        (0, "google_search_attractions", "tavily_search_attractions"),
        (1, "google_search_restaurants", "tavily_search_restaurants"),
        (2, "google_search_activity", "tavily_search_activity"),
        (3, "google_search_transportation", "tavily_search_transportation"),
    ],
)
def test_place_tools_fall_back_when_google_raises(tool_index, google_method, tavily_method):
    tool = PlaceSearchTool()
    google = Mock()
    tavily = Mock()
    getattr(google, google_method).side_effect = RuntimeError("Google unavailable")
    getattr(tavily, tavily_method).return_value = "Tavily result"
    tool.google_places_search = google
    tool.tavily_search = tavily

    result = tool.place_search_tool_list[tool_index].invoke({"place": "Pune"})

    assert "Tavily result" in result
    getattr(tavily, tavily_method).assert_called_once_with("Pune")
