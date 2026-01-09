"""
Pyinfra deployment script for Beehive banner.
Deploys welcome banner to Raspberry Pi 5 via SSH.
"""

from pyinfra.operations import apt, files, server

# Install Python and pip on the Raspberry Pi
apt.packages(
    name='Install Python packages',
    packages=['python3', 'python3-pip'],
    update=True,
    _sudo=True,
)

# Install Python libraries for banner (on the Pi)
# Using --break-system-packages because Raspberry Pi OS uses externally-managed Python environment
server.shell(
    name='Install Python libraries for banner',
    commands=['pip3 install --break-system-packages rich psutil'],
)

# Deploy banner script to Pi
files.put(
    name='Deploy banner script',
    src='files/banner.py',
    dest='/usr/local/bin/banner.py',
    mode='755',
    _sudo=True,
)

# Add banner to bashrc for SSH login display
files.line(
    name='Add banner to .bashrc',
    path='/home/hooke/.bashrc',
    line='/usr/local/bin/banner.py',
    present=True,
)

print("\n✅ Deployment complete! Banner will display on next SSH login to the Pi.")
print("💡 Test it now with: make status")
