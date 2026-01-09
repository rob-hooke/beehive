"""
Pyinfra inventory for Beehive Raspberry Pi deployment.
Reads target host from .env file.
Uses SSH config file for reliable authentication.
"""

import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Get target host from environment variable
# Can be either 'hostname' (from SSH config) or 'user@host'
beehive_host = os.getenv('BEEHIVE_HOST', 'beehive')

# Define hosts to deploy to
# Pyinfra will use SSH config file for authentication
hosts = [beehive_host]
