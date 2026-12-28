"""Systemd service management."""

from src.core.icons import Icons
from src.core.runner import has_tool, run_command
from src.core.ui import print_err, print_ok, run_menu


def _require_systemctl() -> bool:
    if not has_tool("systemctl"):
        print_err("systemctl not found on this system.")
        return False
    return True


def list_running_services() -> None:
    if _require_systemctl():
        run_command(["systemctl", "list-units", "--type=service", "--state=running", "--no-pager"])


def _service_action(action: str) -> None:
    if not _require_systemctl():
        return
    name = input(f"Service name to {action}: ").strip()
    if not name:
        print_err("Service name cannot be empty.")
        return
    if run_command(["systemctl", action, name], sudo=(action != "status")):
        print_ok(f"Service '{name}' {action} completed.")


def show_services_menu() -> None:
    run_menu(
        "Service Manager",
        Icons.SERVICE,
        [
            ("1", Icons.INFO, "List Running Services", list_running_services),
            ("2", Icons.CHART, "Service Status", lambda: _service_action("status")),
            ("3", Icons.OK, "Start Service", lambda: _service_action("start")),
            ("4", Icons.ERR, "Stop Service", lambda: _service_action("stop")),
            ("5", Icons.UPDATE, "Restart Service", lambda: _service_action("restart")),
        ],
    )
