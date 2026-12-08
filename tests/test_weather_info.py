from unittest.mock import Mock, patch

import pytest

from utils.weather_info import WeatherForecastTool


@pytest.mark.parametrize(
    ("method", "endpoint", "extra_params"),
    [
        ("get_current_weather", "weather", {}),
        ("get_forecast_weather", "forecast", {"cnt": 10, "units": "metric"}),
    ],
)
def test_weather_requests_send_expected_parameters(method, endpoint, extra_params):
    response = Mock(status_code=200)
    response.json.return_value = {"weather": "sample"}

    with patch("utils.weather_info.requests.get", return_value=response) as get:
        result = getattr(WeatherForecastTool("weather-key"), method)("Pune, IN")

    assert result == {"weather": "sample"}
    get.assert_called_once_with(
        f"https://api.openweathermap.org/data/2.5/{endpoint}",
        params={"q": "Pune, IN", "appid": "weather-key", **extra_params},
    )


@pytest.mark.parametrize("method", ["get_current_weather", "get_forecast_weather"])
def test_weather_returns_empty_dict_for_api_error(method):
    response = Mock(status_code=404)

    with patch("utils.weather_info.requests.get", return_value=response):
        result = getattr(WeatherForecastTool("weather-key"), method)("Unknown City")

    assert result == {}


@pytest.mark.parametrize("method", ["get_current_weather", "get_forecast_weather"])
def test_weather_propagates_request_errors(method):
    with patch("utils.weather_info.requests.get", side_effect=TimeoutError("timeout")):
        with pytest.raises(TimeoutError, match="timeout"):
            getattr(WeatherForecastTool("weather-key"), method)("Pune")
