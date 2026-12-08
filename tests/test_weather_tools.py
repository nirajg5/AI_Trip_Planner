from unittest.mock import Mock

import pytest

from tools.weather_info_tool import WeatherInfoTool


@pytest.fixture
def weather_tools():
    tools = WeatherInfoTool()
    tools.weather_service = Mock()
    return tools


def test_current_weather_formats_complete_response(weather_tools):
    weather_tools.weather_service.get_current_weather.return_value = {
        "main": {"temp": 21.5},
        "weather": [{"description": "clear sky"}],
    }

    result = weather_tools.weather_tool_list[0].invoke({"city": "Pune"})

    assert result == "Current weather in Pune: 21.5°C, clear sky"


@pytest.mark.parametrize("weather_data", [{}, None])
def test_current_weather_reports_unavailable_response(weather_tools, weather_data):
    weather_tools.weather_service.get_current_weather.return_value = weather_data

    result = weather_tools.weather_tool_list[0].invoke({"city": "Pune"})

    assert result == "Could not fetch weather for Pune"


def test_current_weather_handles_missing_fields(weather_tools):
    weather_tools.weather_service.get_current_weather.return_value = {"weather": []}

    result = weather_tools.weather_tool_list[0].invoke({"city": "Pune"})

    assert result == "Current weather in Pune: N/A°C, N/A"


def test_forecast_reports_empty_response(weather_tools):
    weather_tools.weather_service.get_forecast_weather.return_value = {"list": []}

    result = weather_tools.weather_tool_list[1].invoke({"city": "Pune"})

    assert result == "Could not fetch forecast for Pune"


def test_forecast_handles_missing_fields(weather_tools):
    weather_tools.weather_service.get_forecast_weather.return_value = {
        "list": [{}, {"dt_txt": "2026-12-09 12:00:00", "main": {"temp": 20}, "weather": []}]
    }

    result = weather_tools.weather_tool_list[1].invoke({"city": "Pune"})

    assert "N/A: N/A degree celcius , N/A" in result
    assert "2026-12-09: 20 degree celcius , N/A" in result


def test_forecast_reports_missing_list(weather_tools):
    weather_tools.weather_service.get_forecast_weather.return_value = {"message": "not found"}

    result = weather_tools.weather_tool_list[1].invoke({"city": "Unknown"})

    assert result == "Could not fetch forecast for Unknown"
