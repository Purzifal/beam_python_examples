'''
An example of Beam Constellation
'''

import asyncio
from json import dumps, loads
import websocket
import beam_utils
import config

CONFIG = config
WS = websocket.WebSocket()


@asyncio.coroutine
def connect_constellation():
    '''connect to beam Constellation Server'''

    # Sets the header for the server connection
    header = ['authorization: Bearer {}'.format(CONFIG.ACCESS_TOKEN),
              'x-is-bot: True']

    # Connect to beam Constellation server with header
    WS.connect('wss://constellation.beam.pro/', header=header)

    # Setup the subscruption events that you would like info on
    sub = ['channel:{id}:hosted', 'channel:{id}:followed', 'channel:{id}:subscribed',
           'channel:{id}:resubscribed']

    # packet ID counter
    packetid = 0

    # loops though sub list
    for items in sub:
        # construct the payload
        payload = {'type': 'method', 'method': 'livesubscribe',
                   'params': {'events': [items.format(id=beam_utils.get_channel_id())]},
                   'id': 0}

        # adds 1 to packetid
        packetid += 1
        # Send the payload
        WS.send(dumps(payload))

@asyncio.coroutine
def run():
    '''listens for chat events and prints to the console'''

    # loop while connected
    while WS.connected:
        print(loads(WS.recv()))
    # close connection when not connected
    WS.close()


if __name__ == '__main__':
    beam_utils.run_coroutines(connect_constellation(), run())
