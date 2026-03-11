"""
Pyinfra deployment script for Tailscale configuration.
Authenticates and brings up the Tailscale node on Raspberry Pi 5.
Requires Tailscale to already be installed (run tailscale_install.py first).

Set TAILSCALE_AUTH_KEY in your .env file to use an auth key for headless login,
or leave it unset to get an interactive login URL.
"""

import os

from dotenv import load_dotenv
from pyinfra.operations import server

load_dotenv()

auth_key = os.getenv('TAILSCALE_AUTH_KEY', '')

if auth_key:
    up_command = f'tailscale up --authkey={auth_key} --ssh'
else:
    up_command = 'tailscale up --ssh'

# Bring up Tailscale (authenticate the node)
server.shell(
    name='Bring up Tailscale node',
    commands=[up_command],
    _sudo=True,
)

# Show current Tailscale status
server.shell(
    name='Show Tailscale status',
    commands=['tailscale status'],
    _sudo=True,
)

print("\n✅ Tailscale configured!")
if not auth_key:
    print("💡 If prompted, open the login URL on the Pi to authenticate.")
    print("   Set TAILSCALE_AUTH_KEY in .env for headless/automated login.")
