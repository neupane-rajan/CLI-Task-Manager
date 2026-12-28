"""Safe archive-based backup and restore using Python tarfile."""

import os
import tarfile
from datetime import datetime
from pathlib import Path

from src.core.icons import Icons
from src.core.ui import confirm, print_err, print_header, print_info, print_ok, print_table, run_menu

BACKUP_DIR = Path("system_backups")


def create_backup() -> None:
    print_header("Create Backup", Icons.BACKUP)
    target = input("Directory to back up [default: /etc]: ").strip() or "/etc"
    if not os.path.exists(target):
        print_err(f"Path does not exist: {target}")
        return

    BACKUP_DIR.mkdir(exist_ok=True)
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    archive_path = BACKUP_DIR / f"backup_{stamp}.tar.gz"

    print_info(f"Archiving {target} -> {archive_path} ...")
    try:
        with tarfile.open(archive_path, "w:gz") as tar:
            tar.add(target, arcname=os.path.basename(target))
        print_ok(f"Backup saved to {archive_path}")
    except PermissionError:
        print_err("Permission denied reading some files. Try running with sudo.")
    except Exception as exc:
        print_err(f"Backup failed: {exc}")


def list_backups() -> list[Path]:
    if not BACKUP_DIR.exists():
        return []
    return sorted(BACKUP_DIR.glob("backup_*.tar.gz"))


def restore_backup() -> None:
    print_header("Restore Backup", Icons.RESTORE)
    backups = list_backups()
    if not backups:
        print_info(f"No backups found in {BACKUP_DIR}/")
        return

    rows = [
        (str(i), b.name, f"{b.stat().st_size / (1024 * 1024):.2f} MB")
        for i, b in enumerate(backups, 1)
    ]
    print_table(["#", "Archive", "Size"], rows)

    raw = input("Enter backup # to restore (0 to cancel): ").strip()
    if not raw.isdigit() or int(raw) == 0:
        return
    idx = int(raw) - 1
    if not (0 <= idx < len(backups)):
        print_err("Invalid selection.")
        return

    dest = input("Restore destination directory [default: ./restored]: ").strip() or "./restored"
    if confirm(f"Extract {backups[idx].name} into {dest}?"):
        os.makedirs(dest, exist_ok=True)
        with tarfile.open(backups[idx], "r:gz") as tar:
            tar.extractall(dest, filter="data")
        print_ok(f"Restored to {dest}")


def show_backup_menu() -> None:
    run_menu(
        "Backup & Restore",
        Icons.BACKUP,
        [
            ("1", Icons.BACKUP, "Create Backup", create_backup),
            ("2", Icons.RESTORE, "Restore Backup", restore_backup),
        ],
    )
