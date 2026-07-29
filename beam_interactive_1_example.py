'''
Gets data from Beam Interactive and outputs to console

Based on old version of beam interactive example and updated
'''

import asyncio
from math import isnan
from beam_interactive import start, proto
import beam_utils
import config

CONFIG = config


def join_interactive(channel):
    '''Retrieve interactive connection information.'''
    return beam_utils.api_get(CONFIG.INTERACIVE_URI, channel=channel)


def on_error(error):
    '''Handle error packets.'''
    print('Oh no, there was an error!', error.message)


def on_report(report):
    '''Handle report packets.'''

    # Tactile Mouse Click Control
    for tactile in report.tactile:
        if tactile.pressFrequency:
            print('Tactile report received!', tactile, sep='\n')

    # Joystick Mouse Movement Control
    for joystick in report.joystick:
        if not isnan(joystick.coordMean.x) and not isnan(joystick.coordMean.y):
            print('Joystick report received!', joystick, sep='\n')



@asyncio.coroutine
def run():
    '''Run the interactive app.'''

    # Get the channel ID
    channel_id = beam_utils.get_channel_id()

    # Get Interactive connection information.
    data = join_interactive(channel_id)

    # Initialize a connection with Interactive.
    connection = yield from start(data['address'], channel_id, data['key'])

    # Handlers, to be called when Interactive packets are received.
    handlers = {
        proto.id.error: on_error,
        proto.id.report: on_report
    }

    # wait_message is a coroutine that will return True when it receives
    # a complete packet from Interactive, or False if we got disconnected.
    while (yield from connection.wait_message()):

        # Decode the Interactive packet.
        decoded, _ = connection.get_packet()
        packet_id = proto.id.get_packet_id(decoded)

        # Handle the packet with the proper handler, if its type is known.
        if packet_id in handlers:
            handlers[packet_id](decoded)
        elif decoded is None:
            print('Unknown bytes were received. Uh oh!', packet_id)
        else:
            print('We got packet {} but didn\'t handle it!'.format(packet_id))

    connection.close()


if __name__ == '__main__':
    beam_utils.run_coroutines(run())
