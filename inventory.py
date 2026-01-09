"""
Pyinfra inventory for Beehive Raspberry Pi deployment.
Reads target host from .env file.
"""

import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Get target host from environment variable
beehive_host = os.getenv('BEEHIVE_HOST', 'hooke@10.0.0.150')
ssh_key = os.getenv('BEEHIVE_SSH_KEY', '~/.ssh/id_rsa')

# Define hosts to deploy to
hosts = [beehive_host]

# SSH configuration for hosts
host_data = {
    beehive_host: {
        'ssh_key': ssh_key,
    }
}
