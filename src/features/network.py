"""Network interfaces, ping, and active connections."""

import socket
import psutil

from src.core.icons import Icons
from src.core.runner import run_command
from src.core.ui import print_err, print_header, print_table, run_menu


def show_interfaces() -> None:
    print_header("Network Interfaces", Icons.NET)
    addrs = psutil.net_if_addrs()
    stats = psutil.net_if_stats()
    rows = []
    for iface, addr_list in addrs.items():
        ipv4 = next((a.address for a in addr_list if a.family == socket.AF_INET), "-")
        is_up = "UP" if stats.get(iface) and stats[iface].isup else "DOWN"
        rows.append((iface, is_up, ipv4))
    print_table(["Interface", "State", "IPv4"], rows)


def ping_host() -> None:
    host = input("Host or IP to ping: ").strip()
    if not host:
        print_err("Host cannot be empty.")
        return
    run_command(["ping", "-c", "4", host])


def show_connections() -> None:
    print_header("Listening Ports", Icons.NET)
    rows = []
    try:
        conns = psutil.net_connections(kind="inet")
    except psutil.AccessDenied:
        print_err("Permission denied reading all connections. Try sudo.")
        return
    for c in conns:
        if c.status == "LISTEN":
            laddr = f"{c.laddr.ip}:{c.laddr.port}" if c.laddr else "-"
            rows.append((laddr, str(c.pid or "-"), c.status))
    print_table(["Local Address", "PID", "Status"], rows[:25])


def show_network_menu() -> None:
    run_menu(
        "Network Tools",
        Icons.NET,
        [
            ("1", Icons.NET, "Network Interfaces", show_interfaces),
            ("2", Icons.SPARK, "Ping Host", ping_host),
            ("3", Icons.SECURITY, "Listening Ports", show_connections),
        ],
    )
