'''Tests for beam_interactive_1_example'''

import asyncio

from conftest import RecordingRequest, run_coroutine

import beam_interactive_1_example
import config


class FakeTactile(object):
    '''Stand in for a tactile report entry'''

    def __init__(self, press_frequency):
        self.pressFrequency = press_frequency


class FakeCoordMean(object):
    '''Stand in for joystick mean coordinates'''

    def __init__(self, x_coord, y_coord):
        self.x = x_coord
        self.y = y_coord


class FakeJoystick(object):
    '''Stand in for a joystick report entry'''

    def __init__(self, x_coord, y_coord):
        self.coordMean = FakeCoordMean(x_coord, y_coord)


class FakeReport(object):
    '''Stand in for an interactive report packet'''

    def __init__(self, tactile=None, joystick=None):
        self.tactile = tactile or []
        self.joystick = joystick or []


class FakeConnection(object):
    '''Serves a fixed list of packets to the example run loop'''

    def __init__(self, packets):
        self.packets = list(packets)
        self.current = None
        self.closed = False

    @asyncio.coroutine
    def wait_message(self):
        '''Returns True while packets remain'''
        if not self.packets:
            return False
        self.current = self.packets.pop(0)
        return True

    def get_packet(self):
        '''Returns the decoded packet and its remaining byte count'''
        return self.current, 0

    def close(self):
        '''Records the connection being closed'''
        self.closed = True


class Packet(object):
    '''Decoded packet carrying an identifier understood by the proto stub'''

    def __init__(self, packet_id, message=''):
        self.packet_id = packet_id
        self.message = message


def test_buildurl_appends_path_to_base_uri():
    url = beam_interactive_1_example._buildurl(config.USERSCURRENT_URI)
    assert url == config.BEAM_URI + config.USERSCURRENT_URI


def test_userdata_requests_current_user(monkeypatch):
    request = RecordingRequest({'channel': {'id': 21}})
    monkeypatch.setattr(beam_interactive_1_example.requests, 'get', request)

    assert beam_interactive_1_example.userdata()['channel']['id'] == 21
    assert request.last_call['url'] == config.BEAM_URI + config.USERSCURRENT_URI
    assert request.last_call['headers']['Authorization'] == 'Bearer ' + config.ACCESS_TOKEN


def test_join_interactive_formats_channel_in_url(monkeypatch):
    request = RecordingRequest({'address': 'ws://robot', 'key': 'secret'})
    monkeypatch.setattr(beam_interactive_1_example.requests, 'get', request)

    assert beam_interactive_1_example.join_interactive(8)['key'] == 'secret'
    assert request.last_call['url'] == config.BEAM_URI + 'interactive/8/robot'


def test_on_error_prints_the_error_message(capsys):
    beam_interactive_1_example.on_error(Packet('error', message='broken'))

    assert 'broken' in capsys.readouterr().out


def test_on_report_only_prints_pressed_tactiles(capsys):
    report = FakeReport(tactile=[FakeTactile(0), FakeTactile(3)])

    beam_interactive_1_example.on_report(report)

    assert capsys.readouterr().out.count('Tactile report received!') == 1


def test_on_report_ignores_joysticks_with_nan_coordinates(capsys):
    report = FakeReport(joystick=[FakeJoystick(float('nan'), 0.5),
                                 FakeJoystick(0.5, float('nan')),
                                 FakeJoystick(0.1, 0.2)])

    beam_interactive_1_example.on_report(report)

    assert capsys.readouterr().out.count('Joystick report received!') == 1


def test_run_reports_undecodable_packets(monkeypatch, capsys):
    monkeypatch.setattr(beam_interactive_1_example, 'userdata',
                        lambda: {'channel': {'id': 4}})
    monkeypatch.setattr(beam_interactive_1_example, 'join_interactive',
                        lambda channel: {'address': 'ws://robot', 'key': 'secret'})

    connection = FakeConnection([None])

    @asyncio.coroutine
    def fake_start(address, channel, key):
        return connection

    monkeypatch.setattr(beam_interactive_1_example, 'start', fake_start)

    run_coroutine(beam_interactive_1_example.run())

    assert 'Unknown bytes were received. Uh oh!' in capsys.readouterr().out
    assert connection.closed


def test_run_dispatches_packets_to_handlers(monkeypatch, capsys):
    monkeypatch.setattr(beam_interactive_1_example, 'userdata',
                        lambda: {'channel': {'id': 4}})
    monkeypatch.setattr(beam_interactive_1_example, 'join_interactive',
                        lambda channel: {'address': 'ws://robot', 'key': 'secret'})

    connection = FakeConnection([Packet('error', message='oops'),
                                 Packet('report'),
                                 Packet('unhandled')])
    monkeypatch.setattr(beam_interactive_1_example, 'on_report',
                        lambda report: print('report handled'))

    @asyncio.coroutine
    def fake_start(address, channel, key):
        assert (address, channel, key) == ('ws://robot', 4, 'secret')
        return connection

    monkeypatch.setattr(beam_interactive_1_example, 'start', fake_start)

    run_coroutine(beam_interactive_1_example.run())

    output = capsys.readouterr().out
    assert 'oops' in output
    assert 'report handled' in output
    assert 'We got packet unhandled but didn\'t handle it!' in output
    assert connection.closed
