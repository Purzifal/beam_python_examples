'''Tests for beam_oauth_example'''

from datetime import datetime, timedelta

from conftest import RecordingRequest

import beam_oauth_example
import config


class FakeOAuthSession(object):
    '''Records how the OAuth session was created and used'''

    instances = []

    def __init__(self, client_id, redirect_uri=None, scope=None):
        self.client_id = client_id
        self.redirect_uri = redirect_uri
        self.scope = scope
        FakeOAuthSession.instances.append(self)

    def authorization_url(self, url):
        '''Returns a formed authorization url and state'''
        return url + 'client_id=' + self.client_id, 'state-token'


def test_buildurl_appends_path_to_base_uri():
    url = beam_oauth_example._buildurl(config.AUTHTOKEN_URI)
    assert url == config.BEAM_URI + config.AUTHTOKEN_URI


def test_generate_authorizationcode_opens_authorization_url(monkeypatch):
    FakeOAuthSession.instances = []
    opened = []
    monkeypatch.setattr(beam_oauth_example, 'OAuth2Session', FakeOAuthSession)
    monkeypatch.setattr(beam_oauth_example.webbrowser, 'open_new', opened.append)

    beam_oauth_example.generate_authorizationcode()

    session = FakeOAuthSession.instances[0]
    assert session.client_id == config.CLIENT_ID
    assert session.redirect_uri == config.REDIRECT_URI
    assert session.scope == config.SCOPE
    assert opened == [config.OAUTH_URI + 'client_id=' + config.CLIENT_ID]


def test_get_access_token_posts_the_entered_code(monkeypatch):
    request = RecordingRequest({'access_token': 'token', 'expires_in': 60})
    monkeypatch.setattr(beam_oauth_example.requests, 'post', request)
    monkeypatch.setattr('builtins.input', lambda prompt: 'short-code')

    assert beam_oauth_example.get_access_token()['access_token'] == 'token'
    assert request.last_call['url'] == config.BEAM_URI + config.AUTHTOKEN_URI
    assert request.last_call['data'] == {'client_id': config.CLIENT_ID,
                                        'code': 'short-code',
                                        'redirect_uri': config.REDIRECT_URI,
                                        'grant_type': 'authorization_code'}
    assert request.last_call['headers'] == {'Media-Type': 'application/json'}


def test_run_converts_expiry_seconds_to_a_timestamp(monkeypatch, capsys):
    monkeypatch.setattr(beam_oauth_example, 'generate_authorizationcode', lambda: None)
    monkeypatch.setattr(beam_oauth_example, 'get_access_token',
                        lambda: {'access_token': 'token', 'expires_in': 120})

    before = datetime.now() + timedelta(seconds=120)
    beam_oauth_example.run()
    after = datetime.now() + timedelta(seconds=120)

    printed = capsys.readouterr().out
    expiry = datetime.strptime(printed.split("'expires_in': '")[1].split("'")[0],
                               '%Y-%m-%d %H:%M:%S.%f')
    assert before.replace(microsecond=0) <= expiry.replace(microsecond=0)
    assert expiry.replace(microsecond=0) <= after.replace(microsecond=0)
