'''Tests for beam_interactive_2_example'''

from json import loads

import pytest
from conftest import FakeWebSocket, RecordingRequest, run_coroutine

import beam_interactive_2_example
import config


@pytest.fixture(name='websocket')
def websocket_fixture(monkeypatch):
    '''Replaces the module level websocket with a recording fake'''
    fake = FakeWebSocket()
    monkeypatch.setattr(beam_interactive_2_example, 'WS', fake)
    return fake


def test_buildurl_appends_path_to_base_uri():
    url = beam_interactive_2_example._buildurl(config.INTERACTIVEHOSTS_URI)
    assert url == config.BEAM_URI + config.INTERACTIVEHOSTS_URI


def test_get_endpoints_requests_interactive_hosts(monkeypatch):
    request = RecordingRequest([{'address': 'wss://one'}])
    monkeypatch.setattr(beam_interactive_2_example.requests, 'get', request)

    assert beam_interactive_2_example.get_endpoints() == [{'address': 'wss://one'}]
    assert request.last_call['url'] == config.BEAM_URI + config.INTERACTIVEHOSTS_URI
    assert request.last_call['data'] == {'client_id': config.CLIENT_ID}


def test_random_endpoint_returns_address_of_selected_host(monkeypatch):
    hosts = [{'address': 'wss://one'}, {'address': 'wss://two'}]
    monkeypatch.setattr(beam_interactive_2_example, 'randint', lambda low, high: high)

    assert beam_interactive_2_example._random_endpoint(hosts) == 'wss://two'


def test_random_endpoint_with_single_host():
    assert beam_interactive_2_example._random_endpoint([{'address': 'wss://only'}]) == 'wss://only'


def test_message_sends_json_encoded_payload(websocket):
    run_coroutine(beam_interactive_2_example.message({'type': 'method'}))

    assert loads(websocket.sent[0]) == {'type': 'method'}


def test_connect_interactive_uses_protocol_headers(monkeypatch, websocket):
    monkeypatch.setattr(beam_interactive_2_example, 'get_endpoints',
                        lambda: [{'address': 'wss://interactive'}])

    run_coroutine(beam_interactive_2_example.connect_interactive())

    url, kwargs = websocket.connect_calls[0]
    assert url == 'wss://interactive'
    assert kwargs['header'] == ['Authorization: Bearer {}'.format(config.ACCESS_TOKEN),
                               'X-Interactive-Version: {}'.format(config.GAME_ID),
                               'X-Protocol-Version: 2.0']


def test_recieve_interactive_sends_ready_then_prints_events(monkeypatch, capsys):
    fake = FakeWebSocket(messages=['{"event": "give_input"}'])
    fake.connected = True
    monkeypatch.setattr(beam_interactive_2_example, 'WS', fake)

    run_coroutine(beam_interactive_2_example.recieve_interactive())

    assert loads(fake.sent[0]) == {'type': 'method', 'id': 0, 'method': 'ready',
                                  'params': {'isReady': True}, 'discard': True}
    assert "{'event': 'give_input'}" in capsys.readouterr().out
    assert fake.closed
