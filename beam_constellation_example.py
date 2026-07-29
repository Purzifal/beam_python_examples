'''
An example of Beam Constellation
'''

import asyncio
import sys
import websocket
import beam_helpers
import config

CONFIG = config
WS = websocket.WebSocket()


def get_user_data():
    ''' gets and returns the user information from beam '''
    return beam_helpers.get_json(CONFIG.USERSCURRENT_URI)


@asyncio.coroutine
def connect_constellation():
    '''connect to beam Constellation Server'''

    # Fail early if config.py has not been filled in
    beam_helpers.check_config('ACCESS_TOKEN', 'CLIENT_ID')

    # Sets the header for the server connection
    header = ['authorization: Bearer {}'.format(CONFIG.ACCESS_TOKEN),
              'x-is-bot: True']

    # Connect to beam Constellation server with header
    beam_helpers.connect(WS, 'wss://constellation.beam.pro/', header=header)

    # Setup the subscruption events that you would like info on
    sub = ['channel:{id}:hosted', 'channel:{id}:followed', 'channel:{id}:subscribed',
           'channel:{id}:resubscribed']

    # the channel to subscribe for, looked up once
    channel_id = beam_helpers.require(get_user_data(), 'channel', 'id')

    # packet ID counter
    packetid = 0

    # loops though sub list
    for items in sub:
        # construct the payload
        payload = {'type': 'method', 'method': 'livesubscribe',
                   'params': {'events': [items.format(id=channel_id)]},
                   'id': packetid}

        # adds 1 to packetid
        packetid += 1
        # Send the payload
        beam_helpers.send_json(WS, payload)

@asyncio.coroutine
def run():
    '''listens for chat events and prints to the console'''

    # loop while connected
    while WS.connected:
        event = beam_helpers.receive_json(WS)
        # the server hung up
        if event is None:
            break
        print(event)


if __name__ == '__main__':
    LOOP = asyncio.get_event_loop()

    try:
        LOOP.run_until_complete(connect_constellation())
        LOOP.run_until_complete(run())
    except beam_helpers.BeamError as ERROR:
        sys.exit('constellation example failed: {}'.format(ERROR))
    finally:
        # always close the connection and the loop, even on failure
        WS.close()
        LOOP.close()
