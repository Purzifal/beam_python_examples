'''
Connects to the Beam Interactive 2.0 and outputs
recieved data to the console
'''

import asyncio
import sys

import websocket

import beam_helpers
import config

# enables a detailed trace of what is happening when connecting
# though websockets, Change to False to switch it off
websocket.enableTrace(False)
# Creates the websocket Object
WS = websocket.WebSocket()
CONFIG = config

def get_endpoints():
    '''Gets the Interactive 2.0 server addresses'''
    return beam_helpers.get_json(CONFIG.INTERACTIVEHOSTS_URI)

def _random_endpoint(endpoint):
    return beam_helpers.require(
        beam_helpers.random_entry(endpoint, 'interactive 2.0 hosts'), 'address')

@asyncio.coroutine
def message(msg):
    '''Sends a message to the interactive 2.0 server.'''
    # send the packet to the data
    beam_helpers.send_json(WS, msg)

@asyncio.coroutine
def connect_interactive():
    '''Connects to a randomly selected interactive 2.0 server and authenticates'''
    # gets a random server endpoint
    endpoint = _random_endpoint(get_endpoints())

    # print to console that connecting to a server
    print('Connecting to {} Interactive 2.0 server...'.format(endpoint))

    # Generates header for the connection to the endpoint (REQUIRED)
    header = ['Authorization: Bearer {}'.format(CONFIG.ACCESS_TOKEN),
              'X-Interactive-Version: {}'.format(CONFIG.GAME_ID),
              'X-Protocol-Version: 2.0']
    # connect to server
    beam_helpers.connect(WS, endpoint, header=header)


@asyncio.coroutine
def recieve_interactive():
    '''listens for interactive events and prints to the console'''

    # create a Ready payload
    payload = {"type": "method",
               "id": 0,
               "method": "ready",
               "params": {"isReady": True},
               "discard": True}
    print('Sending Ready message to the connected server')
    # sends the Ready payload to the connected server
    yield from message(payload)

    # loop while connected
    while WS.connected:
        # This can be change to however you wich to handle
        # the interactive events
        event = beam_helpers.receive_json(WS)
        # the server hung up
        if event is None:
            break
        print(event)


if __name__ == '__main__':
    LOOP = asyncio.get_event_loop()

    try:
        LOOP.run_until_complete(connect_interactive())
        LOOP.run_until_complete(recieve_interactive())
    except beam_helpers.BeamError as ERROR:
        sys.exit('interactive 2.0 example failed: {}'.format(ERROR))
    finally:
        # always close the connection and the loop, even on failure
        WS.close()
        LOOP.close()
