# beam_python_examples
Examples on how to do stuff with Beam in python

# Config
Credentials are read from environment variables so they are never stored in the
repository. Set these before running an example:

* `BEAM_ACCESS_TOKEN` - OAuth access token
* `BEAM_CLIENT_ID` - Client ID
* `BEAM_REDIRECT_URI` - optional, defaults to `https://auth.example.com`
* `BEAM_GAME_ID` - optional, only used by the interactive 2.0 example

* **Windows:** `set BEAM_ACCESS_TOKEN=your-token`
* **Raspberry Pi:** `export BEAM_ACCESS_TOKEN='your-token'`

Do not paste your token or client ID into `config.py`, they would get committed.

# Examples
There are examples that cover certain aspects of the services offered by beam.pro. These are:-

* **OAuth** - getting access token data
* **Chat** - connect to chat and send a message
* **Interactive 1** - connect to the channel interactive and recieve packet data (Soon to be depreciated)
* **Interactive 2.0** - Connect to channel interactive 2 and recieve event data
* **Constellation** - Connect to Beam's Constellation server and subscribe to liveloading events

NOTE: All these examples are very basic for their functions and is not ment to be the all in 1 solution. You will need to add your own code if you want to combine things together. I will not do this for you

# Requirements

**Python:** 3.4  
**Libraries:** websocket-client, requests_oauthlib
  * **Windows:** pip install setup.py
  * **Raspberry Pi:** sudo pip3 install setup.py
  
# Run
* **Windows:** python *filename*.py
* **Raspberry Pi:** python3 *filename*.py
