'''Shared fixtures and stubs for the example test suite'''

import asyncio
import os
import sys
import types

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def _install_beam_interactive_stub():
    '''Registers a stub for the third party beam_interactive package

    The Interactive 1 example depends on the deprecated beam_interactive
    library, which is not installable, so a stub is used to import it.
    '''
    if 'beam_interactive' in sys.modules:
        return

    module = types.ModuleType('beam_interactive')

    proto = types.ModuleType('beam_interactive.proto')

    class _Id(object):
        '''Packet identifiers used by the example'''
        error = 'error'
        report = 'report'

        @staticmethod
        def get_packet_id(packet):
            '''Returns the identifier of a decoded packet'''
            return getattr(packet, 'packet_id', None)

    proto.id = _Id
    module.proto = proto

    @asyncio.coroutine
    def start(address, channel, key):
        '''Stubbed connection factory'''
        return (address, channel, key)

    module.start = start

    sys.modules['beam_interactive'] = module
    sys.modules['beam_interactive.proto'] = proto


_install_beam_interactive_stub()


def run_coroutine(coroutine):
    '''Runs a coroutine on a dedicated event loop and returns its result'''
    loop = asyncio.new_event_loop()
    try:
        return loop.run_until_complete(coroutine)
    finally:
        loop.close()


class FakeResponse(object):
    '''Minimal stand in for a requests response'''

    def __init__(self, payload):
        self.payload = payload

    def json(self):
        '''Returns the decoded payload'''
        return self.payload


class RecordingRequest(object):
    '''Callable that records the keyword arguments it was called with'''

    def __init__(self, payload=None):
        self.payload = payload if payload is not None else {}
        self.calls = []

    def __call__(self, **kwargs):
        self.calls.append(kwargs)
        return FakeResponse(self.payload)

    @property
    def last_call(self):
        '''Returns the keyword arguments of the most recent call'''
        return self.calls[-1]


class FakeWebSocket(object):
    '''Records websocket interactions performed by the examples'''

    def __init__(self, messages=None):
        self.connected = False
        self.connect_calls = []
        self.sent = []
        self.closed = False
        self.messages = list(messages or [])

    def connect(self, url, **kwargs):
        '''Records a connection attempt'''
        self.connect_calls.append((url, kwargs))
        self.connected = True

    def send(self, data):
        '''Records a sent payload'''
        self.sent.append(data)

    def recv(self):
        '''Returns the next queued message and disconnects when drained'''
        message = self.messages.pop(0)
        if not self.messages:
            self.connected = False
        return message

    def close(self):
        '''Records the connection being closed'''
        self.closed = True
        self.connected = False
