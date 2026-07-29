'''Tests for beam_chat_example'''

from json import loads

import pytest
from conftest import FakeWebSocket, RecordingRequest, run_coroutine

import beam_chat_example
import config


def _immediate():
    '''Returns an already completed awaitable used to skip the startup delay'''
    async def _noop():
        return None
    return _noop()


@pytest.fixture(name='websocket')
def websocket_fixture(monkeypatch):
    '''Replaces the module level websocket with a recording fake'''
    fake = FakeWebSocket()
    monkeypatch.setattr(beam_chat_example, 'WS', fake)
    return fake


@pytest.fixture(autouse=True)
def reset_packetid(monkeypatch):
    '''Keeps the shared packet counter isolated between tests'''
    monkeypatch.setattr(config, 'PACKETID', 0)


def test_buildurl_appends_path_to_base_uri():
    assert beam_chat_example._buildurl('users/current') == config.BEAM_URI + 'users/current'


def test_get_user_data_requests_current_user(monkeypatch):
    request = RecordingRequest({'channel': {'id': 7}})
    monkeypatch.setattr(beam_chat_example.requests, 'get', request)

    assert beam_chat_example.get_user_data() == {'channel': {'id': 7}}
    assert request.last_call['url'] == config.BEAM_URI + config.USERSCURRENT_URI
    assert request.last_call['data'] == {'client_id': config.CLIENT_ID}
    assert request.last_call['headers']['Authorization'] == 'Bearer ' + config.ACCESS_TOKEN


def test_get_chat_connections_formats_channel_id(monkeypatch):
    request = RecordingRequest({'endpoints': ['ws://one']})
    monkeypatch.setattr(beam_chat_example.requests, 'get', request)

    assert beam_chat_example.get_chat_connections(42) == {'endpoints': ['ws://one']}
    assert request.last_call['url'] == config.BEAM_URI + 'chats/42'


def test_random_chat_endpoint_picks_within_bounds(monkeypatch):
    endpoints = ['ws://one', 'ws://two', 'ws://three']
    calls = []

    def fake_randint(low, high):
        calls.append((low, high))
        return high

    monkeypatch.setattr(beam_chat_example, 'randint', fake_randint)

    assert beam_chat_example.random_chat_endpoint(endpoints) == 'ws://three'
    assert calls == [(0, 2)]


def test_random_chat_endpoint_with_single_endpoint():
    assert beam_chat_example.random_chat_endpoint(['ws://only']) == 'ws://only'


def test_message_wraps_single_argument_in_a_list(websocket):
    beam_chat_example.message('hello', 'msg')

    packet = loads(websocket.sent[0])
    assert packet == {'type': 'method', 'arguments': ['hello'], 'method': 'msg', 'id': 0}


def test_message_keeps_list_arguments_and_increments_packet_id(websocket):
    beam_chat_example.message([1, 2], 'auth')
    beam_chat_example.message([3], 'auth')

    first, second = [loads(payload) for payload in websocket.sent]
    assert first['arguments'] == [1, 2]
    assert first['id'] == 0
    assert second['id'] == 1
    assert config.PACKETID == 2


def test_connect_chat_authenticates_against_selected_endpoint(monkeypatch, websocket):
    monkeypatch.setattr(beam_chat_example, 'get_user_data',
                        lambda: {'channel': {'id': 3, 'userId': 9}})
    monkeypatch.setattr(beam_chat_example, 'get_chat_connections',
                        lambda cid: {'endpoints': ['ws://chat'], 'authkey': 'key'})

    run_coroutine(beam_chat_example.connect_chat())

    assert websocket.connect_calls == [('ws://chat', {})]
    assert loads(websocket.sent[0]) == {'type': 'method',
                                       'arguments': [3, 9, 'key'],
                                       'method': 'auth',
                                       'id': 0}


def test_run_prints_received_events_and_closes(monkeypatch, capsys):
    fake = FakeWebSocket(messages=['{"event": "one"}'])
    fake.connected = True
    monkeypatch.setattr(beam_chat_example, 'WS', fake)
    monkeypatch.setattr(beam_chat_example.asyncio, 'sleep', lambda delay: _immediate())

    run_coroutine(beam_chat_example.run())

    assert loads(fake.sent[0])['arguments'] == ['bot connected to chat']
    assert "{'event': 'one'}" in capsys.readouterr().out
    assert fake.closed
