"""Run from an environment where this checkout is importable as htk."""

import json
from unittest.mock import Mock, patch

import pytest
import requests

from htk.lib.mapbox import geocode


@pytest.fixture(autouse=True)
def isolate_provider():
    with (
        patch.object(geocode, 'get_access_token', return_value='test-token'),
        patch.object(geocode, '_report_exc_info'),
    ):
        yield


@pytest.mark.parametrize(
    'error',
    [
        requests.Timeout('timeout'),
        requests.ConnectionError('connection failed'),
        requests.HTTPError('service unavailable'),
        json.JSONDecodeError('invalid', '', 0),
    ],
)
def test_lookup_failure_returns_empty_context(error):
    with patch.object(geocode.requests, 'get', side_effect=error):
        assert geocode.fetch_mapbox_reverse_geocode_result(1, 2) is None
        assert geocode.reverse_geocode(1, 2) is None
        assert geocode.reverse_geocode_with_context(1, 2) == {}


@pytest.mark.parametrize('payload', [{'features': []}, {}])
def test_empty_results(payload):
    response = Mock()
    response.json.return_value = payload
    with patch.object(geocode.requests, 'get', return_value=response):
        assert geocode.reverse_geocode_with_context(1, 2) == {}


def test_http_status_error():
    response = Mock()
    response.raise_for_status.side_effect = requests.HTTPError('503')
    with patch.object(geocode.requests, 'get', return_value=response):
        assert geocode.reverse_geocode_with_context(1, 2) == {}
    response.json.assert_not_called()


def test_response_json_error():
    response = Mock()
    response.json.side_effect = json.JSONDecodeError('invalid', '', 0)
    with patch.object(geocode.requests, 'get', return_value=response):
        assert geocode.reverse_geocode_with_context(1, 2) == {}


def test_success_preserves_context_and_bounds_request():
    response = Mock()
    response.json.return_value = {
        'features': [
            {
                'place_name': 'Example Place',
                'context': [
                    {'id': 'place.1', 'text': 'Example City'},
                    {'id': 'country.1', 'text': 'Example Country', 'short_code': 'us'},
                ],
            }
        ]
    }
    with patch.object(geocode.requests, 'get', return_value=response) as get:
        assert geocode.reverse_geocode_with_context(1, 2) == {
            'place_name': 'Example Place',
            'place': 'Example City',
            'country': 'Example Country',
            'country_short': 'US',
        }
        assert get.call_args.kwargs['timeout'] == 5


def test_feature_without_context():
    response = Mock()
    response.json.return_value = {'features': [{'place_name': 'Example Place'}]}
    with patch.object(geocode.requests, 'get', return_value=response):
        assert geocode.reverse_geocode_with_context(1, 2) == {
            'place_name': 'Example Place',
        }
