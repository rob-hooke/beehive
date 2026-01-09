#!/usr/bin/env python3
"""
Beehive - Raspberry Pi 5 Homelab Status Banner
Displays system stats with ASCII art on SSH login.
"""

import os
import socket
import subprocess
from datetime import timedelta

try:
    import psutil
    PSUTIL_AVAILABLE = True
except ImportError:
    PSUTIL_AVAILABLE = False

try:
    from rich.console import Console
    from rich.panel import Panel
    from rich.table import Table
    from rich import box
    RICH_AVAILABLE = True
except ImportError:
    RICH_AVAILABLE = False


def get_cpu_temp():
    """Get CPU temperature from Raspberry Pi thermal zone."""
    try:
        with open('/sys/class/thermal/thermal_zone0/temp') as f:
            temp = float(f.read()) / 1000.0
        return temp
    except (FileNotFoundError, ValueError):
        return None


def get_uptime():
    """Get system uptime as a formatted string."""
    try:
        with open('/proc/uptime') as f:
            uptime_seconds = float(f.read().split()[0])
        uptime_delta = timedelta(seconds=int(uptime_seconds))
        days = uptime_delta.days
        hours, remainder = divmod(uptime_delta.seconds, 3600)
        minutes, _ = divmod(remainder, 60)

        if days > 0:
            return f"{days} day{'s' if days != 1 else ''}, {hours} hour{'s' if hours != 1 else ''}"
        elif hours > 0:
            return f"{hours} hour{'s' if hours != 1 else ''}, {minutes} min"
        else:
            return f"{minutes} min"
    except Exception:
        return "Unknown"


def get_memory_info():
    """Get memory usage information."""
    if PSUTIL_AVAILABLE:
        mem = psutil.virtual_memory()
        return {
            'used_gb': mem.used / (1024**3),
            'total_gb': mem.total / (1024**3),
            'percent': mem.percent
        }
    else:
        # Fallback to /proc/meminfo
        try:
            with open('/proc/meminfo') as f:
                lines = f.readlines()
            mem_info = {}
            for line in lines:
                parts = line.split(':')
                if len(parts) == 2:
                    key = parts[0].strip()
                    value = int(parts[1].strip().split()[0])
                    mem_info[key] = value

            total = mem_info.get('MemTotal', 0)
            available = mem_info.get('MemAvailable', 0)
            used = total - available

            return {
                'used_gb': used / (1024**2),
                'total_gb': total / (1024**2),
                'percent': (used / total * 100) if total > 0 else 0
            }
        except Exception:
            return None


def get_disk_info():
    """Get disk usage information for root partition."""
    if PSUTIL_AVAILABLE:
        disk = psutil.disk_usage('/')
        return {
            'used_gb': disk.used / (1024**3),
            'total_gb': disk.total / (1024**3),
            'percent': disk.percent
        }
    else:
        # Fallback to df command
        try:
            result = subprocess.run(['df', '-k', '/'], capture_output=True, text=True)
            lines = result.stdout.strip().split('\n')
            if len(lines) >= 2:
                parts = lines[1].split()
                if len(parts) >= 5:
                    total = int(parts[1]) / (1024**2)  # KB to GB
                    used = int(parts[2]) / (1024**2)
                    percent = int(parts[4].rstrip('%'))
                    return {
                        'used_gb': used,
                        'total_gb': total,
                        'percent': percent
                    }
        except Exception:
            pass
        return None


def get_load_average():
    """Get system load averages."""
    try:
        load1, load5, load15 = os.getloadavg()
        return f"{load1:.2f}, {load5:.2f}, {load15:.2f}"
    except Exception:
        return "Unknown"


def get_docker_count():
    """Count running Docker containers."""
    try:
        result = subprocess.run(['docker', 'ps', '-q'],
                              capture_output=True, text=True, timeout=2)
        container_ids = result.stdout.strip().split('\n')
        count = len([cid for cid in container_ids if cid])
        return count
    except (FileNotFoundError, subprocess.TimeoutExpired):
        return None


def get_status_color(value, thresholds):
    """Get color based on value and thresholds."""
    if value < thresholds['green']:
        return 'green'
    elif value < thresholds['yellow']:
        return 'yellow'
    else:
        return 'red'


def create_progress_bar(percent, width=10):
    """Create a simple progress bar."""
    filled = int(percent / 100 * width)
    bar = '█' * filled + '░' * (width - filled)
    return bar


def display_banner_rich():
    """Display banner using rich library."""
    console = Console()

    # Gather system information
    hostname = socket.gethostname()
    uptime = get_uptime()
    cpu_temp = get_cpu_temp()
    memory = get_memory_info()
    disk = get_disk_info()
    load_avg = get_load_average()
    docker_count = get_docker_count()

    # Create ASCII art header
    ascii_art = """
    ╔══════════════════════════════════════════════════════╗
    ║                     🐝 BEEHIVE 🐝                    ║
    ║           Raspberry Pi 5 Homelab Status              ║
    ╚══════════════════════════════════════════════════════╝
    """

    console.print(ascii_art, style="bold yellow")

    # Create status table
    table = Table(show_header=False, box=box.SIMPLE, padding=(0, 2))
    table.add_column("Label", style="cyan", no_wrap=True)
    table.add_column("Value")

    # Hostname
    table.add_row("Hostname:", f"[bold]{hostname}[/bold]")

    # Uptime
    table.add_row("Uptime:", uptime)

    # CPU Temperature
    if cpu_temp is not None:
        temp_color = get_status_color(cpu_temp, {'green': 60, 'yellow': 75})
        temp_bar = create_progress_bar(min(cpu_temp, 100))
        status_text = "OK" if cpu_temp < 75 else "WARM" if cpu_temp < 85 else "HOT"
        table.add_row(
            "CPU Temp:",
            f"[{temp_color}]{cpu_temp:.1f}°C  [{temp_bar}] {status_text}[/{temp_color}]"
        )

    # Memory
    if memory:
        mem_color = get_status_color(memory['percent'], {'green': 70, 'yellow': 85})
        mem_bar = create_progress_bar(memory['percent'])
        table.add_row(
            "Memory:",
            f"[{mem_color}]{memory['used_gb']:.1f}/{memory['total_gb']:.1f}GB  [{mem_bar}] {memory['percent']:.0f}%[/{mem_color}]"
        )

    # Disk
    if disk:
        disk_color = get_status_color(disk['percent'], {'green': 80, 'yellow': 90})
        disk_bar = create_progress_bar(disk['percent'])
        table.add_row(
            "Disk:",
            f"[{disk_color}]{disk['used_gb']:.0f}/{disk['total_gb']:.0f}GB  [{disk_bar}] {disk['percent']:.0f}%[/{disk_color}]"
        )

    # Load Average
    table.add_row("Load Avg:", load_avg)

    # Docker
    if docker_count is not None:
        docker_text = f"{docker_count} container{'s' if docker_count != 1 else ''} running"
        docker_color = "green" if docker_count > 0 else "dim"
        table.add_row("Docker:", f"[{docker_color}]{docker_text}[/{docker_color}]")

    console.print(table)
    console.print()


def display_banner_simple():
    """Display banner without rich library (fallback)."""
    hostname = socket.gethostname()
    uptime = get_uptime()
    cpu_temp = get_cpu_temp()
    memory = get_memory_info()
    disk = get_disk_info()
    load_avg = get_load_average()
    docker_count = get_docker_count()

    print("\n" + "=" * 56)
    print("                  🐝 BEEHIVE 🐝")
    print("        Raspberry Pi 5 Homelab Status")
    print("=" * 56)

    print(f"  Hostname:    {hostname}")
    print(f"  Uptime:      {uptime}")

    if cpu_temp is not None:
        print(f"  CPU Temp:    {cpu_temp:.1f}°C")

    if memory:
        print(f"  Memory:      {memory['used_gb']:.1f}/{memory['total_gb']:.1f}GB ({memory['percent']:.0f}%)")

    if disk:
        print(f"  Disk:        {disk['used_gb']:.0f}/{disk['total_gb']:.0f}GB ({disk['percent']:.0f}%)")

    print(f"  Load Avg:    {load_avg}")

    if docker_count is not None:
        print(f"  Docker:      {docker_count} container(s) running")

    print("=" * 56 + "\n")


if __name__ == "__main__":
    try:
        if RICH_AVAILABLE:
            display_banner_rich()
        else:
            display_banner_simple()
    except Exception as e:
        # Fallback to simple banner if rich fails
        print(f"Error displaying banner: {e}")
        display_banner_simple()
