"""Disk usage and I/O statistics."""

import psutil

from src.core.icons import Icons
from src.core.ui import print_header, print_table, run_menu


def show_disk_usage() -> None:
    print_header("Disk Partitions", Icons.DISK)
    rows = []
    for part in psutil.disk_partitions(all=False):
        try:
            usage = psutil.disk_usage(part.mountpoint)
        except PermissionError:
            continue
        rows.append((
            part.device,
            part.mountpoint[:24],
            part.fstype,
            f"{usage.used / (1024**3):.1f} GB",
            f"{usage.total / (1024**3):.1f} GB",
            f"{usage.percent}%",
        ))
    print_table(["Device", "Mount", "FS", "Used", "Total", "Use%"], rows)


def show_disk_io() -> None:
    print_header("Disk I/O Counters", Icons.CHART)
    io = psutil.disk_io_counters(perdisk=True)
    rows = [
        (
            name,
            f"{stats.read_bytes / (1024**2):.1f} MB",
            f"{stats.write_bytes / (1024**2):.1f} MB",
            str(stats.read_count),
            str(stats.write_count),
        )
        for name, stats in list(io.items())[:15]
    ]
    print_table(["Disk", "Read", "Write", "Reads", "Writes"], rows)


def show_disk_menu() -> None:
    run_menu(
        "Disk Tools",
        Icons.DISK,
        [
            ("1", Icons.DISK, "Partition Usage", show_disk_usage),
            ("2", Icons.CHART, "Disk I/O Stats", show_disk_io),
        ],
    )
