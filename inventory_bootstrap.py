"""
Pyinfra inventory for SSH bootstrap — uses password authentication.
Used only for the initial connection after a fresh OS install,
before SSH key auth has been set up.

Required .env variables:
  BEEHIVE_BOOTSTRAP_HOST  - IP or user@IP of the Pi (e.g. hooke@10.0.0.150)
  BEEHIVE_SSH_PASSWORD    - SSH password for initial login
"""

import os

from dotenv import load_dotenv

load_dotenv()

bootstrap_host = os.getenv('BEEHIVE_BOOTSTRAP_HOST', 'hooke@10.0.0.150')
ssh_password = os.getenv('BEEHIVE_SSH_PASSWORD', '')

# Split "user@host" into separate ssh_user / hostname for pyinfra tuple format
if '@' in bootstrap_host:
    ssh_user, hostname = bootstrap_host.split('@', 1)
else:
    ssh_user, hostname = None, bootstrap_host

host_data = {
    'ssh_password': ssh_password,
    'ssh_strict_host_key_checking': 'accept-new',
}
if ssh_user:
    host_data['ssh_user'] = ssh_user

hosts = [(hostname, host_data)]
