"""
Pyinfra deployment script for SSH bootstrapping after a fresh OS install.
Copies your SSH public key to the Pi and optionally hardens SSH config.

Run this ONCE after a fresh OS install using password authentication:
  make ssh-bootstrap

After this step, all other make targets will use key-based auth.

Required .env variables:
  BEEHIVE_SSH_PUBKEY  - path to your local SSH public key (default: ~/.ssh/id_rsa.pub)
  BEEHIVE_USER        - the user on the Pi (default: hooke)
"""

import os
from pathlib import Path

from dotenv import load_dotenv
from pyinfra.operations import files, server

load_dotenv()

pi_user = os.getenv('BEEHIVE_USER', 'hooke')
pubkey_path = os.path.expanduser(os.getenv('BEEHIVE_SSH_PUBKEY', '~/.ssh/id_rsa.pub'))

pubkey = Path(pubkey_path).read_text().strip()

# Ensure .ssh directory exists with correct permissions
server.shell(
    name='Create .ssh directory',
    commands=[
        f'mkdir -p /home/{pi_user}/.ssh',
        f'chmod 700 /home/{pi_user}/.ssh',
        f'chown {pi_user}:{pi_user} /home/{pi_user}/.ssh',
    ],
    _sudo=True,
)

# Add public key to authorized_keys
files.line(
    name='Add SSH public key to authorized_keys',
    path=f'/home/{pi_user}/.ssh/authorized_keys',
    line=pubkey,
    present=True,
    _sudo=True,
)

# Fix permissions on authorized_keys
server.shell(
    name='Fix authorized_keys permissions',
    commands=[
        f'chmod 600 /home/{pi_user}/.ssh/authorized_keys',
        f'chown {pi_user}:{pi_user} /home/{pi_user}/.ssh/authorized_keys',
    ],
    _sudo=True,
)

# Disable SSH password authentication
files.line(
    name='Disable SSH password authentication',
    path='/etc/ssh/sshd_config',
    line='PasswordAuthentication no',
    replace='PasswordAuthentication.*',
    present=True,
    _sudo=True,
)

# Reload SSH daemon to apply config change
server.shell(
    name='Reload SSH daemon',
    commands=['systemctl reload sshd'],
    _sudo=True,
)

print(f"\n✅ SSH bootstrap complete!")
print(f"   Key from {pubkey_path} added to {pi_user}@Pi.")
print("   Password authentication has been disabled.")
print("   You can now use 'make deploy' and other targets normally.")
