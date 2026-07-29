from setuptools import setup

setup(name='beam_python_examples',
      version='1.0',
      description='Examples on how to do stuff with Beam',
      author='CAPGames',
      author_email='spectrumbot@capgames.co.uk',
      url='https://github.com/capgames/beam_python_examples',
      install_requires=[
          # minimum versions that contain the security fixes for these
          # libraries (certificate verification, CVE-2018-18074, CVE-2021-33880)
          'requests>=2.20.0',
          'requests_oauthlib>=1.0.0',
          'websocket-client>=1.2.0',
      ],
)
