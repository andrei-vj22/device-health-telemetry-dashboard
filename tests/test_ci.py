"""CI tests for Jenkins. No real Cisco device or Webex calls are made."""
from types import SimpleNamespace
from unittest.mock import MagicMock

import pytest
import requests

from alerts import webex
from monitoring.thresholds import check_thresholds
from netconf import connection


# ---------- Threshold monitoring ----------

@pytest.mark.parametrize("metric, value, level", [
    ("cpu_usage", 70, "WARNING"),
    ("cpu_usage", 95, "CRITICAL"),
    ("memory_usage", 75, "WARNING"),
    ("memory_usage", 90, "CRITICAL"),
])
def test_high_usage_is_detected(metric, value, level):
    alerts = check_thresholds({metric: value})
    assert len(alerts) == 1
    assert alerts[0].startswith(f"[{level}]")


def test_normal_usage_has_no_alerts():
    assert check_thresholds({"cpu_usage": 69.9, "memory_usage": 74.9}) == []


@pytest.mark.parametrize("value", [None, "abc", -1, 101, float("nan"), True])
def test_invalid_values_are_ignored(value):
    assert check_thresholds({"cpu_usage": value, "memory_usage": value}) == []


# ---------- Device / interface status ----------

def fake_telemetry(monkeypatch, statuses):
    """Run get_device_telemetry against a fake NETCONF device."""
    items = "".join(
        f"<interface><name>Gi1/0/{i}</name><oper-status>{status}</oper-status></interface>"
        for i, status in enumerate(statuses, 1)
    )

    def fake_get(filter):
        if "interfaces-state" in filter[1]:
            xml = f"<data><interfaces-state>{items}</interfaces-state></data>"
        else:
            xml = "<data/>"
        return SimpleNamespace(data_xml=xml)

    device = MagicMock()
    device.server_capabilities = []
    device.get_config.return_value = SimpleNamespace(
        data_xml="<data><hostname>TestSwitch</hostname></data>"
    )
    device.get.side_effect = fake_get

    fake_manager = MagicMock()
    fake_manager.connect.return_value.__enter__.return_value = device

    monkeypatch.setattr(connection, "manager", fake_manager)
    monkeypatch.setattr(connection.socket, "gethostbyname", lambda host: "192.0.2.1")

    return connection.get_device_telemetry(username="test", password="test")


@pytest.mark.parametrize("statuses, overall, up, down", [
    (["up", "up"], "UP", 2, 0),
    (["up", "down"], "PARTIAL", 1, 1),
    (["down", "down"], "DOWN", 0, 2),
    ([], "UNKNOWN", 0, 0),
])
def test_interface_status(monkeypatch, statuses, overall, up, down):
    result = fake_telemetry(monkeypatch, statuses)
    assert result["connection_status"] == "Connected"
    assert result["device_name"] == "TestSwitch"
    assert result["interface_status"] == overall
    assert result["total_interfaces"] == len(statuses)
    assert result["interfaces_up"] == up
    assert result["interfaces_down"] == down


def test_missing_password_is_rejected(monkeypatch):
    monkeypatch.delenv("NETCONF_PASSWORD", raising=False)
    with pytest.raises(ValueError):
        connection.get_device_telemetry()


# ---------- Webex integration ----------

@pytest.fixture
def mock_post(monkeypatch):
    secrets = {"WEBEX_ACCESS_TOKEN": "fake-token", "WEBEX_ROOM_ID": "fake-room"}
    monkeypatch.setattr(webex, "st", SimpleNamespace(secrets=secrets))
    post = MagicMock()
    monkeypatch.setattr(webex.requests, "post", post)
    return post


def test_webex_success(mock_post):
    mock_post.return_value.status_code = 200
    mock_post.return_value.json.return_value = {"id": "message-1"}

    assert webex.send_webex_alert("test alert") == {"id": "message-1"}
    mock_post.assert_called_once()
    assert mock_post.call_args.kwargs["json"] == {
        "roomId": "fake-room", "markdown": "test alert"
    }


@pytest.mark.parametrize("status", [401, 404, 429, 500])
def test_webex_api_failure(mock_post, status):
    mock_post.return_value.status_code = status
    mock_post.return_value.text = "error"
    with pytest.raises(RuntimeError, match=str(status)):
        webex.send_webex_alert("test alert")


def test_webex_network_failure(mock_post):
    mock_post.side_effect = requests.ConnectionError("offline")
    with pytest.raises(requests.ConnectionError):
        webex.send_webex_alert("test alert")


@pytest.mark.parametrize("missing", ["WEBEX_ACCESS_TOKEN", "WEBEX_ROOM_ID"])
def test_webex_missing_credentials(mock_post, missing):
    del webex.st.secrets[missing]
    with pytest.raises(ValueError):
        webex.send_webex_alert("test alert")
    mock_post.assert_not_called()