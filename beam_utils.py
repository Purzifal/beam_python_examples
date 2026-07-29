'''
Shared helpers used by the Beam examples

Contains the common API request, endpoint selection and asyncio event
loop code that each example previously duplicated.
'''

import asyncio
from random import choice
import requests
import config

CONFIG = config


def build_url(path):
    '''Joins an API endpoint path onto the Beam base API URL'''
    return CONFIG.BEAM_URI + path


def api_get(path, **params):
    '''Performs an authenticated GET request against the Beam API

    The path may contain format placeholders which are filled with the
    given keyword arguments, e.g. api_get(CONFIG.CHATSCID_URI, cid=1234)
    '''
    # Create Data for request
    data = dict(client_id=CONFIG.CLIENT_ID)
    # Creates the header for the request
    header = {'Media-Type': 'application/json',
              'Authorization': 'Bearer ' + CONFIG.ACCESS_TOKEN}
    # Get the request and return the responce
    url = build_url(path.format(**params))
    return requests.get(url=url, data=data, headers=header).json()


def get_user_data():
    '''gets and returns the user information from beam'''
    return api_get(CONFIG.USERSCURRENT_URI)


def get_channel_id():
    '''returns the channel ID of the authenticated user'''
    return get_user_data()['channel']['id']


def random_endpoint(endpoints):
    '''returns a random endpoint from a list of endpoints'''
    return choice(endpoints)


def run_coroutines(*coroutines):
    '''Runs the given coroutines to completion on a new event loop'''
    loop = asyncio.get_event_loop()

    try:
        for coroutine in coroutines:
            loop.run_until_complete(coroutine)
    finally:
        loop.close()
