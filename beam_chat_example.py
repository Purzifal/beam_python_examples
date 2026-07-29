'''
A very basic chat bot using asyncio

If running on windows, run the command, chcp 65001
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

def get_chat_connections(cid):
    '''Gets the chat server information'''
    return beam_helpers.get_json(CONFIG.CHATSCID_URI.format(cid=cid))

def random_chat_endpoint(endpoints):
    '''rerurns a random chat server to connect to'''
    return beam_helpers.random_entry(endpoints, 'chat endpoints')

def message(msg, method):
    '''Sends a chat message.'''
    # if msg is not a list then make it a list
    if not isinstance(msg, list):
        msg = [msg]

    # set up packet to send
    packet = {'type': 'method',
              'arguments': msg,
              'method': method,
              'id': CONFIG.PACKETID}

    # increment the PACKETID by 1
    CONFIG.PACKETID += 1

    # send the packet to the data
    beam_helpers.send_json(WS, packet)

@asyncio.coroutine
def connect_chat():
    '''Connects to a randomly selected chat server and authenticates'''
    # Connect to random selected chat server

    #get user data and connection information
    udata = get_user_data()
    channel_id = beam_helpers.require(udata, 'channel', 'id')
    chatinfo = get_chat_connections(channel_id)
    endpoint = random_chat_endpoint(chatinfo.get('endpoints'))

    # print to console that connecting to a server
    print('connecting to {} ...'.format(endpoint))

    # connect to server
    beam_helpers.connect(WS, endpoint)

    # create auth payload
    payload = [channel_id,
               beam_helpers.require(udata, 'channel', 'userId'),
               beam_helpers.require(chatinfo, 'authkey')]

    # send auth payload to the connected server
    message(payload, 'auth')

@asyncio.coroutine
def run():
    '''listens for chat events and prints to the console'''
    # adds a delay to allow authentocation to process
    yield from asyncio.sleep(1)
    # sends a message to chat to say that the bot is connected
    message('bot connected to chat', 'msg')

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
        LOOP.run_until_complete(connect_chat())
        LOOP.run_until_complete(run())
    except beam_helpers.BeamError as ERROR:
        sys.exit('chat example failed: {}'.format(ERROR))
    finally:
        # always close the connection and the loop, even on failure
        WS.close()
        LOOP.close()
