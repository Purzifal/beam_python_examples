'''
Interact with Beam API and get access token information
'''

from datetime import datetime, timedelta
import sys
import webbrowser
from requests_oauthlib import OAuth2Session
import beam_helpers
import config

CONFIG = config

def generate_authorizationcode():
    ''' Generates the authorization code '''

    # The client ID has to be filled in before anything can be requested
    beam_helpers.check_config('CLIENT_ID')

    # Sets up the OAuth URL to generate authorization code
    oauth = OAuth2Session(CONFIG.CLIENT_ID,
                          redirect_uri=CONFIG.REDIRECT_URI,
                          scope=CONFIG.SCOPE)
    # Forms an authorization URL
    authorization_url, _ = oauth.authorization_url(CONFIG.OAUTH_URI)

    # Opens a new tab in browser for permission agreement and
    # short code retrieval, the URL is printed as well because
    # webbrowser cannot always find a browser to open
    print('Authorize this app at {}'.format(authorization_url))
    if not webbrowser.open_new(authorization_url):
        print('No browser could be opened, open the URL above by hand',
              file=sys.stderr)

def get_access_token():
    ''' Gets Access token from a authorization code entered by the user '''

     # Get the user to enter the authorization code
    code = input('Please enter your authorization code : ')

    if not code.strip():
        raise beam_helpers.BeamError('no authorization code was entered')

    # Creates the data used to send to the the beam API to access
    # the access and refresh token information
    data = dict(client_id=CONFIG.CLIENT_ID, code=code,
                redirect_uri=CONFIG.REDIRECT_URI,
                grant_type='authorization_code')

    # Generates the header for the request
    header = {'Media-Type': 'application/json'}

    # gets the the Access and Refresh tokens and returns them
    # to be processed
    responce = beam_helpers.request_json('POST',
                                         beam_helpers.buildurl(CONFIG.AUTHTOKEN_URI),
                                         data=data, headers=header)

    # Beam answers with HTTP 200 and an error body when the code or the
    # client details are wrong, so it has to be checked here
    if 'error' in responce:
        raise beam_helpers.BeamError('Beam rejected the authorization code: {}'
                                     .format(responce))

    return responce

def run():
    ''' get access token information and save to the data base '''
    # Generate authorization code
    generate_authorizationcode()

    # Get and store access token information
    data = get_access_token()

    # adds the 'expires_in' seconds to the current date and time
    expires_in = beam_helpers.require(data, 'expires_in')
    expire_conversion = datetime.now() + timedelta(seconds=expires_in)

    # updates the access token expiry to date and time format
    data['expires_in'] = expire_conversion.__str__()

    # prints the OAuth data to the console
    print(data)

if __name__ == '__main__':
    try:
        run()
    except beam_helpers.BeamError as ERROR:
        sys.exit('oauth example failed: {}'.format(ERROR))
