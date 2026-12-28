"""OS, distro, and package manager detection."""

import platform
from dataclasses import dataclass
from typing import Dict, List, Optional

from src.core.runner import has_tool


@dataclass(frozen=True)
class PackageManagerSpec:
    name: str
    update: List[str]
    upgrade: List[str]
    clean: List[str]
    check_updates: List[str]
    search: List[str]


PACKAGE_MANAGERS: Dict[str, PackageManagerSpec] = {
    "pacman": PackageManagerSpec(
        name="pacman",
        update=["pacman", "-Sy"],
        upgrade=["pacman", "-Syu", "--noconfirm"],
        clean=["pacman", "-Sc", "--noconfirm"],
        check_updates=["pacman", "-Qu"],
        search=["pacman", "-Ss"],
    ),
    "apt": PackageManagerSpec(
        name="apt",
        update=["apt", "update"],
        upgrade=["apt", "upgrade", "-y"],
        clean=["apt", "autoremove", "-y"],
        check_updates=["apt", "list", "--upgradable"],
        search=["apt", "search"],
    ),
    "dnf": PackageManagerSpec(
        name="dnf",
        update=["dnf", "check-update"],
        upgrade=["dnf", "upgrade", "-y"],
        clean=["dnf", "autoremove", "-y"],
        check_updates=["dnf", "list", "updates"],
        search=["dnf", "search"],
    ),
    "zypper": PackageManagerSpec(
        name="zypper",
        update=["zypper", "refresh"],
        upgrade=["zypper", "update", "-y"],
        clean=["zypper", "clean", "--all"],
        check_updates=["zypper", "list-updates"],
        search=["zypper", "search"],
    ),
}


def detect_package_manager() -> Optional[PackageManagerSpec]:
    """Detect the first available Linux package manager."""
    if platform.system().lower() != "linux":
        return None
    for binary, spec in PACKAGE_MANAGERS.items():
        if has_tool(binary):
            return spec
    return None
