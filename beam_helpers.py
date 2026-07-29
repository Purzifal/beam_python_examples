'''
Shared helpers for the examples so that failures are reported instead of
being hidden: HTTP problems, non JSON bodies, missing response fields and
websocket errors are all turned into a BeamError with enough context to
work out what went wrong.
'''

from json import dumps, loads
from random import choice
import requests
import websocket
import config

CONFIG = config

# Seconds to wait for the Beam API before giving up
TIMEOUT = 10

# Values that config.py ships with and that have to be replaced by the user
PLACEHOLDER_PREFIX = 'REPLACE_WITH'


class BeamError(Exception):
    '''Raised when Beam cannot be reached or returns unusable data.'''


def buildurl(path):
    '''Builds a full API URL from a path'''
    return CONFIG.BEAM_URI + path


def check_config(*names):
    '''Raises BeamError if any of the named config values is still a placeholder'''
    missing = [name for name in names
               if str(getattr(CONFIG, name, '')).startswith(PLACEHOLDER_PREFIX)]
    if missing:
        raise BeamError('config.py still holds placeholder values for: {}. '
                        'Edit config.py before running the examples.'
                        .format(', '.join(missing)))


def auth_header():
    '''Builds the authenticated request header used by the API calls'''
    check_config('ACCESS_TOKEN', 'CLIENT_ID')
    return {'Media-Type': 'application/json',
            'Authorization': 'Bearer ' + CONFIG.ACCESS_TOKEN}


def request_json(method, url, **kwargs):
    '''Performs a request and returns the decoded JSON body

    Raises BeamError when the request fails, when Beam answers with an
    error status or when the body is not JSON.
    '''
    kwargs.setdefault('timeout', TIMEOUT)
    try:
        response = requests.request(method, url, **kwargs)
    except requests.RequestException as error:
        raise BeamError('{} {} failed: {}'.format(method, url, error)) from error

    if not response.ok:
        raise BeamError('{} {} returned HTTP {}: {}'
                        .format(method, url, response.status_code,
                                response.text.strip()[:200]))

    try:
        return response.json()
    except ValueError as error:
        raise BeamError('{} {} did not return JSON: {}'
                        .format(method, url, response.text.strip()[:200])) from error


def get_json(path, **kwargs):
    '''Performs an authenticated GET against an API path'''
    return request_json('GET', buildurl(path),
                        data=dict(client_id=CONFIG.CLIENT_ID),
                        headers=auth_header(), **kwargs)


def require(payload, *keys):
    '''Reads nested keys out of a payload, raising BeamError when one is absent'''
    value = payload
    for depth, key in enumerate(keys):
        if not isinstance(value, dict) or key not in value:
            raise BeamError('{} is missing from the Beam response: {!r}'
                            .format('.'.join(keys[:depth + 1]), payload))
        value = value[key]
    return value


def random_entry(entries, description):
    '''Picks a random entry, raising BeamError when there is nothing to pick'''
    if not isinstance(entries, list) or not entries:
        raise BeamError('Beam returned no {}: {!r}'.format(description, entries))
    return choice(entries)


def connect(websock, endpoint, header=None):
    '''Connects a websocket, raising BeamError when the connection fails'''
    try:
        websock.connect(endpoint, header=header or [])
    except (websocket.WebSocketException, OSError) as error:
        raise BeamError('could not connect to {}: {}'.format(endpoint, error)) from error


def send_json(websock, payload):
    '''Sends a JSON payload, raising BeamError when the send fails'''
    try:
        websock.send(dumps(payload))
    except (websocket.WebSocketException, OSError) as error:
        raise BeamError('could not send {}: {}'.format(payload, error)) from error


def receive_json(websock):
    '''Returns the next event as a dict, or None once the server hangs up

    Raises BeamError when reading fails for any other reason or when the
    frame is not JSON.
    '''
    try:
        frame = websock.recv()
    except websocket.WebSocketConnectionClosedException:
        return None
    except (websocket.WebSocketException, OSError) as error:
        raise BeamError('reading from the server failed: {}'.format(error)) from error

    if not frame:
        return None

    try:
        return loads(frame)
    except ValueError as error:
        raise BeamError('received a non JSON frame: {!r}'.format(frame)) from error
