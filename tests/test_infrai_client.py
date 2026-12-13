from unittest.mock import Mock

import pytest

from infrai_client import InfraiClient, InfraiError


def response(status, envelope):
    return Mock(status_code=status, headers={"Retry-After": "0.25"}, json=lambda: envelope)


def test_429_failure_envelope_retries_before_raising(monkeypatch):
    monkeypatch.setenv("INFRAI_API_KEY", "test")
    request = Mock(side_effect=[
        response(429, {"ok": False, "error": {"code": "RATE_LIMITED"}}),
        response(200, {"ok": True, "data": {"message_id": "m1"}}),
    ])
    sleep = Mock()
    monkeypatch.setattr("infrai_client.requests.request", request)
    monkeypatch.setattr("infrai_client.time.sleep", sleep)
    assert InfraiClient(queue="test").publish({"event": "test"}) == {"message_id": "m1"}
    assert request.call_count == 2
    sleep.assert_called_once_with(0.25)


def test_429_retry_budget_preserves_error(monkeypatch):
    monkeypatch.setenv("INFRAI_API_KEY", "test")
    request = Mock(return_value=response(429, {"ok": False, "error": {"code": "RATE_LIMITED"}}))
    sleep = Mock()
    monkeypatch.setattr("infrai_client.requests.request", request)
    monkeypatch.setattr("infrai_client.time.sleep", sleep)
    with pytest.raises(InfraiError) as exc:
        InfraiClient(queue="test").consume()
    assert exc.value.status == 429
    assert exc.value.code == "RATE_LIMITED"
    assert request.call_count == 4
    assert sleep.call_count == 3
