"""Safe subprocess execution helpers."""

import os
import shutil
import subprocess
from typing import Optional, Sequence

from src.core.ui import print_err


def has_tool(name: str) -> bool:
    """Return True if an executable is available on PATH."""
    return shutil.which(name) is not None


def run_command(
    command: Sequence[str],
    sudo: bool = False,
    capture: bool = False,
) -> Optional[subprocess.CompletedProcess]:
    """Run a command safely without mutating the caller's list."""
    if not command:
        return None

    cmd = list(command)
    if sudo and os.name != "nt" and hasattr(os, "geteuid") and os.geteuid() != 0:
        cmd.insert(0, "sudo")

    try:
        return subprocess.run(
            cmd,
            check=True,
            text=True,
            capture_output=capture,
        )
    except subprocess.CalledProcessError as exc:
        print_err(f"Command failed ({exc.returncode}): {' '.join(cmd)}")
        return None
    except FileNotFoundError:
        print_err(f"Command not found: {cmd[0]}")
        return None
