"""System monitoring & hardware info powered by psutil."""

import platform
import time
from datetime import timedelta
import psutil

from src.core.icons import Icons
from src.core.ui import print_header, print_table, run_menu


def get_cpu_usage() -> float:
    return psutil.cpu_percent(interval=0.2)


def get_memory_usage() -> dict:
    mem = psutil.virtual_memory()
    return {
        "percent": mem.percent,
        "used_gb": round(mem.used / (1024**3), 2),
        "total_gb": round(mem.total / (1024**3), 2),
    }


def get_cpu_temperature() -> str:
    try:
        temps = psutil.sensors_temperatures()
        if not temps:
            return "N/A"
        for key in ("coretemp", "k10temp", "cpu_thermal", "acpitz"):
            if key in temps and temps[key]:
                return f"{temps[key][0].current:.1f}"
        first = next(iter(temps.values()))
        return f"{first[0].current:.1f}" if first else "N/A"
    except Exception:
        return "N/A"


def get_uptime() -> str:
    seconds = int(time.time() - psutil.boot_time())
    return str(timedelta(seconds=seconds))


def show_system_info() -> None:
    print_header("System Information", Icons.OS)
    mem = get_memory_usage()
    rows = [
        ("OS", f"{platform.system()} {platform.release()}"),
        ("Architecture", platform.machine()),
        ("Hostname", platform.node()),
        ("CPU Cores", f"{psutil.cpu_count(logical=False)} physical / {psutil.cpu_count()} logical"),
        ("CPU Usage", f"{get_cpu_usage()}%"),
        ("Memory", f"{mem['used_gb']} / {mem['total_gb']} GB ({mem['percent']}%)"),
        ("Temperature", f"{get_cpu_temperature()} °C"),
        ("Uptime", get_uptime()),
    ]
    print_table(["Property", "Value"], rows)


def show_resource_usage() -> None:
    print_header("Resource Usage", Icons.CHART)
    per_core = psutil.cpu_percent(interval=0.3, percpu=True)
    rows = [(f"Core {i}", f"{pct}%") for i, pct in enumerate(per_core)]
    swap = psutil.swap_memory()
    rows.append(("Swap", f"{swap.used / (1024**3):.2f} / {swap.total / (1024**3):.2f} GB ({swap.percent}%)"))
    print_table(["Resource", "Usage"], rows)


def show_monitor_menu() -> None:
    run_menu(
        "System Monitor",
        Icons.CHART,
        [
            ("1", Icons.OS, "System Overview", show_system_info),
            ("2", Icons.CPU, "Per-Core & Swap Usage", show_resource_usage),
        ],
    )
