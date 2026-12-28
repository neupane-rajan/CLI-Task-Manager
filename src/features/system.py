"""System logs, safe cleanup, and power actions."""

import os
import platform
import shutil

from src.core.icons import Icons
from src.core.platform import detect_package_manager
from src.core.runner import has_tool, run_command
from src.core.ui import confirm, print_err, print_header, print_info, print_ok, print_warn, run_menu


def show_logs() -> None:
    print_header("Recent System Logs", Icons.LOGS)
    if has_tool("journalctl"):
        run_command(["journalctl", "-n", "40", "--no-pager"])
    else:
        print_warn("journalctl not found.")


def clean_system() -> None:
    print_header("System Cleanup", Icons.CLEAN)
    if not confirm("Clean package cache, old journal logs, and user thumbnails?"):
        return

    pm = detect_package_manager()
    if pm:
        run_command(pm.clean, sudo=True)

    if has_tool("journalctl"):
        run_command(["journalctl", "--vacuum-time=3d"], sudo=True)

    # Resolve real user home even when invoked under sudo
    sudo_user = os.environ.get("SUDO_USER")
    home = os.path.expanduser(f"~{sudo_user}") if sudo_user else os.path.expanduser("~")
    thumbs = os.path.join(home, ".cache", "thumbnails")
    if os.path.isdir(thumbs):
        shutil.rmtree(thumbs, ignore_errors=True)
        print_info(f"Cleared {thumbs}")

    print_ok("System cleanup completed.")


def _power_action(action: str, linux_flag: str, win_flag: str) -> None:
    if not confirm(f"Are you sure you want to {action} the system?"):
        print_info(f"{action.capitalize()} cancelled.")
        return

    os_name = platform.system().lower()
    if os_name in ("linux", "darwin"):
        run_command(["shutdown", linux_flag, "now"], sudo=True)
    elif os_name == "windows":
        run_command(["shutdown", win_flag, "/t", "0"])
    else:
        print_err(f"Unsupported OS: {os_name}")


def show_system_menu() -> None:
    run_menu(
        "System & Power",
        Icons.POWER,
        [
            ("1", Icons.LOGS, "View System Logs", show_logs),
            ("2", Icons.CLEAN, "Clean System Caches", clean_system),
            ("3", Icons.RESTART, "Restart System", lambda: _power_action("restart", "-r", "/r")),
            ("4", Icons.POWER, "Shutdown System", lambda: _power_action("shutdown", "-h", "/s")),
        ],
    )
