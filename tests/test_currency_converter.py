from unittest.mock import Mock, patch

import pytest

from utils.currency_converter import CurrencyConverter


@pytest.mark.parametrize(
    ("amount", "rate", "expected"),
    [(10, 83.2, 832), (0, 83.2, 0), (-10, 2, -20), (10, 0, 0)],
)
def test_convert_amount(amount, rate, expected):
    response = Mock(status_code=200)
    response.json.return_value = {"conversion_rates": {"INR": rate}}

    with patch("utils.currency_converter.requests.get", return_value=response) as get:
        result = CurrencyConverter("test-key").convert(amount, "USD", "INR")

    assert result == expected
    get.assert_called_once_with(
        "https://v6.exchangerate-api.com/v6/test-key/latest/USD"
    )


def test_convert_raises_for_unknown_target_currency():
    response = Mock(status_code=200)
    response.json.return_value = {"conversion_rates": {"EUR": 0.92}}

    with patch("utils.currency_converter.requests.get", return_value=response):
        with pytest.raises(ValueError, match="JPY not found in exchange rates"):
            CurrencyConverter("test-key").convert(10, "USD", "JPY")


def test_convert_raises_for_non_success_response():
    response = Mock(status_code=401)
    response.json.return_value = {"error-type": "invalid-key"}

    with patch("utils.currency_converter.requests.get", return_value=response):
        with pytest.raises(Exception, match="API call failed"):
            CurrencyConverter("bad-key").convert(1, "USD", "INR")


def test_convert_propagates_network_errors():
    with patch(
        "utils.currency_converter.requests.get", side_effect=TimeoutError("timed out")
    ):
        with pytest.raises(TimeoutError, match="timed out"):
            CurrencyConverter("test-key").convert(1, "USD", "INR")


def test_convert_reports_malformed_success_payload():
    response = Mock(status_code=200)
    response.json.return_value = {}

    with patch("utils.currency_converter.requests.get", return_value=response):
        with pytest.raises(KeyError, match="conversion_rates"):
            CurrencyConverter("test-key").convert(1, "USD", "INR")
