"""Readings sent to the backend are kept, with or without a timestamp."""
import calendar
import os
import sys
import time

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import iot_serial_bridge


@pytest.fixture
def server(monkeypatch):
    """The backend without its USB listener and without the cloud."""
    monkeypatch.setattr(iot_serial_bridge, "start_serial_bridge", lambda callback=None: None)
    monkeypatch.delitem(sys.modules, "server", raising=False)
    import server
    monkeypatch.setattr(server, "push_to_firebase_cloud", lambda packet: None)
    return server


def test_reading_without_a_timestamp_gets_the_current_time(server):
    server.push_telemetry({"temperature": 19.5})
    latest = server.get_latest_telemetry()
    assert latest["temperature"] == 19.5
    sent_at = time.strptime(latest["timestamp"], "%Y-%m-%dT%H:%M:%SZ")
    assert abs(calendar.timegm(sent_at) - time.time()) < 5


def test_reading_keeps_the_timestamp_it_came_with(server):
    server.push_telemetry({"temperature": 19.5, "timestamp": "2026-01-02T03:04:05Z"})
    assert server.get_latest_telemetry()["timestamp"] == "2026-01-02T03:04:05Z"
