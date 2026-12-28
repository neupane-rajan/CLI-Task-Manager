"""TaskMaster — Modular Linux System Manager."""

import platform
import shutil
import sys

from colorama import Fore, Style

from src.core.icons import Icons
from src.core.ui import center_block, clear_screen, pause, print_err, print_info, visible_len
from src.features import backup, disk, monitor, network, packages, processes, security, services, system

BANNER_LARGE = [
    " ██████╗██╗     ██╗  ████████╗ █████╗ ███████╗██╗  ██╗███╗   ███╗ █████╗ ███╗   ██╗ █████╗  ██████╗ ███████╗██████╗ ",
    "██╔════╝██║     ██║  ╚══██╔══╝██╔══██╗██╔════╝██║ ██╔╝████╗ ████║██╔══██╗████╗  ██║██╔══██╗██╔════╝ ██╔════╝██╔══██╗",
    "██║     ██║     ██║     ██║   ███████║███████╗█████╔╝ ██╔████╔██║███████║██╔██╗ ██║███████║██║  ███╗█████╗  ██████╔╝",
    "██║     ██║     ██║     ██║   ██╔══██║╚════██║██╔═██╗ ██║╚██╔╝██║██╔══██║██║╚██╗██║██╔══██║██║   ██║██╔══╝  ██╔══██╗",
    "╚██████╗███████╗██║     ██║   ██║  ██║███████║██║  ██╗██║ ╚═╝ ██║██║  ██║██║ ╚████║██║  ██║╚██████╔╝███████╗██║  ██║",
    " ╚═════╝╚══════╝╚═╝     ╚═╝   ╚═╝  ╚═╝╚══════╝╚═╝  ╚═╝╚═╝     ╚═╝╚═╝  ╚═╝╚═╝  ╚═══╝╚═╝  ╚═╝ ╚═════╝ ╚══════╝╚═╝  ╚═╝",
]

BANNER_SMALL = [
    "▄███╗██╗  ██╗  ████╗ ▄███╗ ▄███╗██╗ █╗ █▄ ▄█╗ ▄███╗ ██╗ █╗ ▄███╗ ▄███╗████╗ ███╗ ",
    "██╔═╝██║  ██║  ╚██╔╝██╔██╗██▄═╝ ███╔╝  █████║██╔██╗███╗█║██╔██╗██╔═╝ ███╔╝██╔█╗",
    "██║  ██║  ██║   ██║ █████║╚═██╗ ██╔█╗  ██▀██║█████║██╔██║█████║██║█╗ ██╔═╝ ███╔╝",
    "╚███╗████╗██╝   ╚═╝ ╚═╝╚═╝████╝ ╚═╝╚╝  ╚╝ ╚═╝╚═╝╚═╝╚═╝╚═╝╚═╝╚═╝╚███╝ ████╗██╚█╗",
]

BANNER_COLORS = [Fore.CYAN, Fore.CYAN, Fore.BLUE, Fore.BLUE, Fore.MAGENTA, Fore.MAGENTA]


def _box_line(content: str, width: int, border_color: str = Fore.MAGENTA) -> str:
    """Center content inside a box of given inner width."""
    vlen = visible_len(content)
    left = max((width - vlen) // 2, 0)
    right = max(width - vlen - left, 0)
    return f"{border_color}│{' ' * left}{content}{Style.RESET_ALL}{' ' * right}{border_color}│"


def _build_banner() -> str:
    """Pick the banner that fits the terminal and apply the color gradient."""
    columns = shutil.get_terminal_size().columns
    art = BANNER_LARGE if columns >= len(BANNER_LARGE[0]) else BANNER_SMALL
    return "\n".join(
        f"{BANNER_COLORS[i]}{Style.BRIGHT}{line}" for i, line in enumerate(art)
    ) + Style.RESET_ALL


def render_dashboard() -> None:
    """Display a centered, compact big heading, live status bar, and main menu."""
    cpu = monitor.get_cpu_usage()
    mem = monitor.get_memory_usage()
    temp = monitor.get_cpu_temperature()
    uptime = monitor.get_uptime()
    host = platform.node()

    sub_line = f"{Fore.CYAN}{Icons.OS}  Linux System Manager   {Fore.MAGENTA}•   {Fore.CYAN}{Icons.HOST} {host}"
    status_line = (
        f"{Fore.CYAN}{Icons.CPU} CPU: {Fore.WHITE}{cpu:>4.1f}%   "
        f"{Fore.GREEN}{Icons.RAM} RAM: {Fore.WHITE}{mem['percent']:>4.1f}%   "
        f"{Fore.YELLOW}{Icons.TEMP} Temp: {Fore.WHITE}{temp}°C   "
        f"{Fore.BLUE}{Icons.CLOCK} {Fore.WHITE}{uptime}"
    )

    w = max(visible_len(sub_line), visible_len(status_line), 64) + 6

    header = "\n".join([
        f"{Fore.MAGENTA}╭{'─' * w}╮",
        _box_line(sub_line, w),
        f"{Fore.MAGENTA}├{'─' * w}┤",
        _box_line(status_line, w),
        f"{Fore.MAGENTA}╰{'─' * w}╯{Style.RESET_ALL}",
    ])

    col = (w - 1) // 2
    col_r = w - 1 - col
    menu_rows = [
        ("1", Icons.CHART, "System Monitor", "5", Icons.SERVICE, "Service Manager"),
        ("2", Icons.PROC, "Process Manager", "6", Icons.PKG, "Package Manager"),
        ("3", Icons.DISK, "Disk Tools", "7", Icons.BACKUP, "Backup & Restore"),
        ("4", Icons.NET, "Network Tools", "8", Icons.SECURITY, "Security Tools"),
    ]

    menu_lines = [f"{Fore.CYAN}╭{'─' * col}┬{'─' * col_r}╮"]
    for k1, i1, l1, k2, i2, l2 in menu_rows:
        left = f"   {k1}. {i1}  {l1}".ljust(col)
        right = f"   {k2}. {i2}  {l2}".ljust(col_r)
        menu_lines.append(f"│{Fore.WHITE}{left}{Fore.CYAN}│{Fore.WHITE}{right}{Fore.CYAN}│")
    menu_lines.append(f"├{'─' * col}┴{'─' * col_r}┤")
    footer_left = f"   9. {Icons.POWER}  System, Logs & Power"
    footer_right = f"0. {Icons.EXIT}  Exit   "
    gap = " " * max(w - len(footer_left) - len(footer_right), 1)
    menu_lines.append(f"│{Fore.YELLOW}{footer_left}{gap}{Fore.RED}{footer_right}{Fore.CYAN}│")
    menu_lines.append(f"╰{'─' * w}╯{Style.RESET_ALL}")

    print(center_block(_build_banner()))
    print(center_block(header))
    print()
    print(center_block("\n".join(menu_lines)))


def main() -> None:
    handlers = {
        "1": monitor.show_monitor_menu,
        "2": processes.show_process_menu,
        "3": disk.show_disk_menu,
        "4": network.show_network_menu,
        "5": services.show_services_menu,
        "6": packages.show_packages_menu,
        "7": backup.show_backup_menu,
        "8": security.show_security_menu,
        "9": system.show_system_menu,
    }

    while True:
        clear_screen()
        render_dashboard()
        try:
            choice = input(f"\n{Fore.MAGENTA}{Icons.ARROW} Select (0-9): {Style.RESET_ALL}").strip()
            if choice == "0":
                print_info("Goodbye!")
                sys.exit(0)
            handler = handlers.get(choice)
            if handler:
                handler()
            else:
                print_err("Invalid choice. Please enter 0-9.")
                pause()
        except KeyboardInterrupt:
            print()
            print_info("Exiting TaskMaster...")
            sys.exit(0)
        except Exception as exc:
            print_err(f"Unexpected error: {exc}")
            pause()


if __name__ == "__main__":
    main()