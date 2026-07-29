'''
Gets data from Beam Interactive and outputs to console

Based on old version of beam interactive example and updated
'''

import asyncio
import sys
from math import isnan
from beam_interactive import start, proto
import beam_helpers
import config

CONFIG = config

def userdata():
    ''' gets and returns the user information from beam '''
    return beam_helpers.get_json(CONFIG.USERSCURRENT_URI)


def join_interactive(channel):
    '''Retrieve interactive connection information.'''
    return beam_helpers.get_json(CONFIG.INTERACIVE_URI.format(channel=channel))


def on_error(error):
    '''Handle error packets.'''
    print('Oh no, there was an error!', error.message, file=sys.stderr)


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
    channel_id = beam_helpers.require(userdata(), 'channel', 'id')

    # Get Interactive connection information.
    data = join_interactive(channel_id)
    address = beam_helpers.require(data, 'address')
    key = beam_helpers.require(data, 'key')

    # Initialize a connection with Interactive.
    try:
        connection = yield from start(address, channel_id, key)
    except OSError as error:
        raise beam_helpers.BeamError('could not connect to {}: {}'
                                     .format(address, error)) from error

    # Handlers, to be called when Interactive packets are received.
    handlers = {
        proto.id.error: on_error,
        proto.id.report: on_report
    }

    try:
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
                print('Unknown bytes were received. Uh oh!', packet_id, file=sys.stderr)
            else:
                print('We got packet {} but didn\'t handle it!'.format(packet_id),
                      file=sys.stderr)
    finally:
        # close the connection whatever happened in the loop above
        connection.close()


if __name__ == '__main__':
    LOOP = asyncio.get_event_loop()

    try:
        LOOP.run_until_complete(run())
    except beam_helpers.BeamError as ERROR:
        sys.exit('interactive 1 example failed: {}'.format(ERROR))
    finally:
        LOOP.close()
