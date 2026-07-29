'''Tests for beam_constellation_example'''

from json import loads

import pytest
from conftest import FakeWebSocket, RecordingRequest, run_coroutine

import beam_constellation_example
import config


@pytest.fixture(name='websocket')
def websocket_fixture(monkeypatch):
    '''Replaces the module level websocket with a recording fake'''
    fake = FakeWebSocket()
    monkeypatch.setattr(beam_constellation_example, 'WS', fake)
    return fake


def test_buildurl_appends_path_to_base_uri():
    url = beam_constellation_example._buildurl(config.USERSCURRENT_URI)
    assert url == config.BEAM_URI + config.USERSCURRENT_URI


def test_get_user_data_requests_current_user(monkeypatch):
    request = RecordingRequest({'channel': {'id': 11}})
    monkeypatch.setattr(beam_constellation_example.requests, 'get', request)

    assert beam_constellation_example.get_user_data()['channel']['id'] == 11
    assert request.last_call['url'] == config.BEAM_URI + config.USERSCURRENT_URI
    assert request.last_call['headers'] == {'Media-Type': 'application/json',
                                           'Authorization': 'Bearer ' + config.ACCESS_TOKEN}


def test_connect_constellation_sends_authenticated_header(monkeypatch, websocket):
    monkeypatch.setattr(beam_constellation_example, 'get_user_data',
                        lambda: {'channel': {'id': 5}})

    run_coroutine(beam_constellation_example.connect_constellation())

    url, kwargs = websocket.connect_calls[0]
    assert url == 'wss://constellation.beam.pro/'
    assert kwargs['header'] == ['authorization: Bearer {}'.format(config.ACCESS_TOKEN),
                               'x-is-bot: True']


def test_connect_constellation_subscribes_to_every_event(monkeypatch, websocket):
    monkeypatch.setattr(beam_constellation_example, 'get_user_data',
                        lambda: {'channel': {'id': 5}})

    run_coroutine(beam_constellation_example.connect_constellation())

    payloads = [loads(payload) for payload in websocket.sent]
    assert [payload['params']['events'] for payload in payloads] == [['channel:5:hosted'],
                                                                    ['channel:5:followed'],
                                                                    ['channel:5:subscribed'],
                                                                    ['channel:5:resubscribed']]
    assert {payload['method'] for payload in payloads} == {'livesubscribe'}


def test_run_prints_events_until_disconnected(monkeypatch, capsys):
    fake = FakeWebSocket(messages=['{"a": 1}', '{"b": 2}'])
    fake.connected = True
    monkeypatch.setattr(beam_constellation_example, 'WS', fake)

    run_coroutine(beam_constellation_example.run())

    output = capsys.readouterr().out
    assert "{'a': 1}" in output
    assert "{'b': 2}" in output
    assert fake.closed


def test_run_closes_immediately_when_not_connected(monkeypatch):
    fake = FakeWebSocket()
    monkeypatch.setattr(beam_constellation_example, 'WS', fake)

    run_coroutine(beam_constellation_example.run())

    assert fake.closed
