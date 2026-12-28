"""Package manager operations (pacman, apt, dnf, zypper)."""

from src.core.icons import Icons
from src.core.platform import detect_package_manager
from src.core.runner import run_command
from src.core.ui import confirm, print_err, print_info, print_ok, run_menu


def _get_pm():
    pm = detect_package_manager()
    if not pm:
        print_err("No supported package manager found (pacman, apt, dnf, zypper).")
    return pm


def update_and_upgrade() -> None:
    pm = _get_pm()
    if not pm:
        return
    print_info(f"Updating package lists ({pm.name})...")
    if not run_command(pm.update, sudo=True):
        return
    print_info("Checking for available upgrades...")
    run_command(pm.check_updates)
    if confirm("Proceed with system upgrade?"):
        if run_command(pm.upgrade, sudo=True):
            print_ok("System upgrade completed.")


def clean_package_cache() -> None:
    pm = _get_pm()
    if not pm:
        return
    if confirm(f"Clean package cache using {pm.name}?"):
        if run_command(pm.clean, sudo=True):
            print_ok("Package cache cleaned.")


def search_package() -> None:
    pm = _get_pm()
    if not pm:
        return
    query = input("Package keyword to search: ").strip()
    if not query:
        return
    run_command([*pm.search, query])


def show_packages_menu() -> None:
    run_menu(
        "Package Manager",
        Icons.PKG,
        [
            ("1", Icons.UPDATE, "Update & Upgrade System", update_and_upgrade),
            ("2", Icons.INFO, "Search Packages", search_package),
            ("3", Icons.CLEAN, "Clean Package Cache", clean_package_cache),
        ],
    )
