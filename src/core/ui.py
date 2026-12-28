"""Shared terminal UI helpers with rounded boxes and Nerd Font icons."""

import os
import re
import shutil
from typing import Callable, Sequence, Tuple
from colorama import Fore, Style, init

from src.core.icons import Icons

init(autoreset=True)

MenuItem = Tuple[str, str, str, Callable[[], None]]  # (key, icon, label, handler)
_ANSI_RE = re.compile(r"\x1b\[[0-9;]*m")


def visible_len(text: str) -> int:
    """Return printable length of text without ANSI color codes."""
    return len(_ANSI_RE.sub("", text))


def center_block(block: str) -> str:
    """Center a multi-line box/block horizontally in the terminal."""
    cols = shutil.get_terminal_size((80, 24)).columns
    lines = block.splitlines()
    if not lines:
        return block
    max_w = max(visible_len(line) for line in lines)
    pad = " " * max((cols - max_w) // 2, 0)
    return "\n".join(f"{pad}{line}" if line else "" for line in lines)


def clear_screen() -> None:
    """Clear the terminal screen cross-platform."""
    os.system("cls" if os.name == "nt" else "clear")


def print_ok(msg: str) -> None:
    print(f"{Fore.GREEN}{Icons.OK}  {msg}{Style.RESET_ALL}")


def print_err(msg: str) -> None:
    print(f"{Fore.RED}{Icons.ERR}  {msg}{Style.RESET_ALL}")


def print_warn(msg: str) -> None:
    print(f"{Fore.YELLOW}{Icons.WARN}  {msg}{Style.RESET_ALL}")


def print_info(msg: str) -> None:
    print(f"{Fore.CYAN}{Icons.INFO}  {msg}{Style.RESET_ALL}")


def print_header(title: str, icon: str = Icons.TASK) -> None:
    """Render a clean, rounded section header."""
    inner = f" {icon}  {title} "
    width = max(len(inner) + 4, 44)
    pad = width - len(inner)
    left = pad // 2
    right = pad - left
    print(f"\n{Fore.MAGENTA}╭{'─' * width}╮")
    print(f"│{' ' * left}{Fore.WHITE}{Style.BRIGHT}{inner}{Style.RESET_ALL}{Fore.MAGENTA}{' ' * right}│")
    print(f"╰{'─' * width}╯{Style.RESET_ALL}")


def confirm(prompt: str, default: bool = False) -> bool:
    """Ask for a yes/no confirmation."""
    hint = "Y/n" if default else "y/N"
    ans = input(f"{Fore.YELLOW}{Icons.WARN}  {prompt} [{hint}]: {Style.RESET_ALL}").strip().lower()
    if not ans:
        return default
    return ans in ("y", "yes")


def pause() -> None:
    input(f"\n{Fore.CYAN}{Icons.ARROW} Press Enter to continue...{Style.RESET_ALL}")


def print_table(headers: Sequence[str], rows: Sequence[Sequence[str]], color: str = Fore.CYAN) -> None:
    """Render a clean Unicode table without external dependencies."""
    if not rows:
        print_info("No data to display.")
        return

    widths = [len(h) for h in headers]
    for row in rows:
        for i, cell in enumerate(row):
            widths[i] = max(widths[i], len(str(cell)))

    def fmt_row(vals: Sequence[str]) -> str:
        return " │ ".join(str(v).ljust(widths[i]) for i, v in enumerate(vals))

    top = "─┬─".join("─" * w for w in widths)
    mid = "─┼─".join("─" * w for w in widths)
    bot = "─┴─".join("─" * w for w in widths)

    print(f"{color}╭─{top}─╮{Style.RESET_ALL}")
    print(f"{color}│ {Fore.WHITE}{Style.BRIGHT}{fmt_row(headers)}{Style.RESET_ALL}{color} │{Style.RESET_ALL}")
    print(f"{color}├─{mid}─┤{Style.RESET_ALL}")
    for row in rows:
        print(f"{color}│ {Fore.WHITE}{fmt_row(row)}{color} │{Style.RESET_ALL}")
    print(f"{color}╰─{bot}─╯{Style.RESET_ALL}")


def run_menu(title: str, icon: str, items: Sequence[MenuItem]) -> None:
    """Generic menu loop driven by a list of (key, icon, label, handler)."""
    dispatch = {key: handler for key, _, _, handler in items}

    while True:
        print_header(title, icon)
        width = 44
        print(f"{Fore.CYAN}╭{'─' * width}╮")
        for key, item_icon, label, _ in items:
            line = f" {key:>2}. {item_icon}  {label}"
            print(f"│{Fore.WHITE}{line.ljust(width)}{Fore.CYAN}│")
        back_line = f"  0. {Icons.EXIT}  Back"
        print(f"├{'─' * width}┤")
        print(f"│{Fore.YELLOW}{back_line.ljust(width)}{Fore.CYAN}│")
        print(f"╰{'─' * width}╯{Style.RESET_ALL}")

        choice = input(f"\n{Fore.MAGENTA}{Icons.ARROW} Choice: {Style.RESET_ALL}").strip()
        if choice == "0":
            break
        handler = dispatch.get(choice)
        if handler:
            try:
                handler()
            except KeyboardInterrupt:
                print_warn("Action cancelled.")
            except Exception as exc:
                print_err(f"Error: {exc}")
        else:
            print_err("Invalid choice. Please try again.")
        pause()
