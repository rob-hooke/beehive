"""
Pyinfra deployment script for Pi-hole installation.
Installs Pi-hole on Raspberry Pi 5 using the official installer.

After installation, set your router's DNS to the Pi's IP address.
"""

from pyinfra.operations import apt, server

# Install curl if not present
apt.packages(
    name='Install curl',
    packages=['curl'],
    update=True,
    _sudo=True,
)

# Run the official Pi-hole installer
server.shell(
    name='Run Pi-hole installer',
    commands=['curl -sSL https://install.pi-hole.net | bash'],
)

print("\n✅ Pi-hole installed!")
print("   Admin interface: http://10.0.0.150/admin")
print("   Set your router's DNS server to: 10.0.0.150")
print("   Set admin password with: pihole -a -p <password>")
