'''
A very basic chat bot using asyncio

If running on windows, run the command, chcp 65001
'''

import asyncio
from json import dumps, loads
import websocket
import beam_utils
import config

CONFIG = config
WS = websocket.WebSocket()

def get_chat_connections(cid):
    '''Gets the chat server information'''
    return beam_utils.api_get(CONFIG.CHATSCID_URI, cid=cid)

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
    WS.send(dumps(packet))

@asyncio.coroutine
def connect_chat():
    '''Connects to a randomly selected chat server and authenticates'''
    # Connect to random selected chat server

    #get user data and connection information
    udata = beam_utils.get_user_data()
    chatinfo = get_chat_connections(udata['channel']['id'])
    endpoint = beam_utils.random_endpoint(chatinfo['endpoints'])

    # print to console that connecting to a server
    print('connecting to {} ...'.format(endpoint))

    # connect to server
    WS.connect(endpoint)

    # create auth payload
    payload = [udata['channel']['id'],
               udata['channel']['userId'],
               chatinfo['authkey']]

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
        print(loads(WS.recv()))
    # close connection when not connected
    WS.close()


if __name__ == '__main__':
    beam_utils.run_coroutines(connect_chat(), run())
