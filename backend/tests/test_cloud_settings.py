"""The cloud database is optional: with no address set, nothing may leave this computer."""
import json
import os
import sys

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import iot_serial_bridge
import live_usb_reader
import test_stream

SETTING = "FIREBASE_DATABASE_URL"
READING = {"device_id": "test-node", "temperature": 21.0}


class FakeResponse:
    status = 200

    def __init__(self, body):
        self.body = body

    def read(self):
        return json.dumps(self.body).encode("utf-8")

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False


@pytest.fixture
def sent(monkeypatch):
    """Replaces the network. Returns the (method, address) of every request the code tried to make."""
    requests = []

    def fake_urlopen(req, timeout=None):
        requests.append((req.get_method(), req.full_url))
        return FakeResponse(READING)

    monkeypatch.setattr("urllib.request.urlopen", fake_urlopen)
    return requests


@pytest.fixture(params=["", "   ", None], ids=["empty", "spaces", "missing"])
def no_address(request, monkeypatch):
    if request.param is None:
        monkeypatch.delenv(SETTING, raising=False)
    else:
        monkeypatch.setenv(SETTING, request.param)


@pytest.fixture(params=["https://db.example", "https://db.example/"], ids=["plain", "trailing-slash"])
def with_address(request, monkeypatch):
    monkeypatch.setenv(SETTING, request.param)


CLOUD = "https://db.example/sensorReadings/latest.json"


def test_bridge_sends_nothing_without_an_address(no_address, sent):
    iot_serial_bridge.push_to_firebase_cloud(READING)
    assert sent == []


def test_bridge_reads_nothing_without_an_address(no_address, sent):
    assert iot_serial_bridge.fetch_from_firebase_cloud() is None
    assert sent == []


def test_usb_reader_only_sends_to_this_computer_without_an_address(no_address, sent):
    live_usb_reader.push_to_ui(READING)
    assert sent == [("POST", live_usb_reader.API_PUSH_URL)]


def test_test_stream_only_sends_to_this_computer_without_an_address(no_address, sent):
    test_stream.push_reading()
    assert sent == [("POST", test_stream.BACKEND_URL)]


def test_bridge_sends_to_the_address_that_is_set(with_address, sent):
    iot_serial_bridge.push_to_firebase_cloud(READING)
    assert sent == [("PUT", CLOUD)]


def test_bridge_reads_from_the_address_that_is_set(with_address, sent):
    assert iot_serial_bridge.fetch_from_firebase_cloud() == READING
    assert sent == [("GET", CLOUD)]


def test_usb_reader_also_sends_to_the_address_that_is_set(with_address, sent):
    live_usb_reader.push_to_ui(READING)
    assert sent == [("POST", live_usb_reader.API_PUSH_URL), ("PUT", CLOUD)]


def test_test_stream_also_sends_to_the_address_that_is_set(with_address, sent):
    test_stream.push_reading()
    assert sent == [("POST", test_stream.BACKEND_URL), ("PUT", CLOUD)]
