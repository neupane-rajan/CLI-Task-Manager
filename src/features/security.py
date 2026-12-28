"""Security checks, firewall status, and audit."""

import os

from src.core.icons import Icons
from src.core.runner import has_tool, run_command
from src.core.ui import print_header, print_info, print_warn, run_menu
from src.features.network import show_connections


def firewall_status() -> None:
    if has_tool("ufw"):
        run_command(["ufw", "status", "verbose"], sudo=True)
    elif has_tool("firewall-cmd"):
        run_command(["firewall-cmd", "--state"])
    else:
        print_warn("Neither ufw nor firewalld is installed.")


def failed_logins() -> None:
    if has_tool("journalctl"):
        run_command(["journalctl", "-u", "sshd", "-n", "30", "--no-pager"], sudo=True)
    else:
        print_warn("journalctl not available.")


def security_audit() -> None:
    print_header("Security Audit", Icons.SECURITY)
    firewall_status()
    show_connections()
    sshd_cfg = "/etc/ssh/sshd_config"
    if os.path.exists(sshd_cfg):
        print_info("SSH PermitRootLogin setting:")
        run_command(["grep", "-i", "PermitRootLogin", sshd_cfg])


def show_security_menu() -> None:
    run_menu(
        "Security Tools",
        Icons.SECURITY,
        [
            ("1", Icons.SECURITY, "Firewall Status", firewall_status),
            ("2", Icons.NET, "Listening Ports", show_connections),
            ("3", Icons.LOGS, "Failed SSH Logins", failed_logins),
            ("4", Icons.SPARK, "Quick Security Audit", security_audit),
        ],
    )
