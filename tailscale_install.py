"""
Pyinfra deployment script for Tailscale installation.
Installs Tailscale on Raspberry Pi 5 via the official install script.
Run tailscale_configure.py afterwards to authenticate and bring up the node.
"""

from pyinfra.operations import apt, server

# Add Tailscale apt repository signing key and source
server.shell(
    name='Add Tailscale apt repository',
    commands=[
        'curl -fsSL https://pkgs.tailscale.com/stable/raspbian/bookworm.noarmor.gpg | tee /usr/share/keyrings/tailscale-archive-keyring.gpg >/dev/null',
        'curl -fsSL https://pkgs.tailscale.com/stable/raspbian/bookworm.tailscale-keyring.list | tee /etc/apt/sources.list.d/tailscale.list',
    ],
    _sudo=True,
)

# Install Tailscale package
apt.packages(
    name='Install Tailscale',
    packages=['tailscale'],
    update=True,
    _sudo=True,
)

# Enable and start the Tailscale daemon
server.shell(
    name='Enable and start tailscaled',
    commands=['systemctl enable --now tailscaled'],
    _sudo=True,
)

print("\n✅ Tailscale installed! Run 'make tailscale-configure' to authenticate and bring up the node.")
