"""Process inspection and management."""

import psutil

from src.core.icons import Icons
from src.core.ui import confirm, print_err, print_header, print_ok, print_table, run_menu


def list_top_processes(limit: int = 15) -> None:
    print_header("Top Processes (by CPU)", Icons.PROC)
    procs = []
    for p in psutil.process_iter(["pid", "name", "username", "cpu_percent", "memory_percent"]):
        try:
            info = p.info
            procs.append(info)
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            continue

    procs.sort(key=lambda x: x.get("cpu_percent") or 0.0, reverse=True)
    rows = [
        (
            str(p["pid"]),
            (p["name"] or "")[:24],
            (p["username"] or "")[:14],
            f"{p.get('cpu_percent') or 0.0:.1f}%",
            f"{p.get('memory_percent') or 0.0:.1f}%",
        )
        for p in procs[:limit]
    ]
    print_table(["PID", "Name", "User", "CPU", "MEM"], rows)


def search_processes() -> None:
    query = input("Search process name: ").strip().lower()
    if not query:
        return
    rows = []
    for p in psutil.process_iter(["pid", "name", "status", "memory_percent"]):
        try:
            name = p.info["name"] or ""
            if query in name.lower():
                rows.append((str(p.info["pid"]), name[:28], p.info["status"], f"{p.info['memory_percent']:.1f}%"))
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            continue
    print_table(["PID", "Name", "Status", "MEM"], rows)


def kill_process() -> None:
    raw = input("Enter PID to terminate: ").strip()
    if not raw.isdigit():
        print_err("Invalid PID.")
        return
    pid = int(raw)
    try:
        proc = psutil.Process(pid)
        if confirm(f"Terminate '{proc.name()}' (PID {pid})?"):
            proc.terminate()
            print_ok(f"Sent SIGTERM to PID {pid}.")
    except psutil.NoSuchProcess:
        print_err(f"Process {pid} not found.")
    except psutil.AccessDenied:
        print_err(f"Permission denied for PID {pid}. Try running with sudo.")


def show_process_menu() -> None:
    run_menu(
        "Process Manager",
        Icons.PROC,
        [
            ("1", Icons.CHART, "Top Processes", list_top_processes),
            ("2", Icons.INFO, "Search Process", search_processes),
            ("3", Icons.ERR, "Kill Process", kill_process),
        ],
    )
