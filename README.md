# CLI Task Manager

A lightweight, modular Linux system manager for the terminal with a clean Nerd Font UI.

![CLI Task Manager](image/project.png)

## Features

- **System Monitor** — Live CPU, RAM, temperature, uptime, and per-core usage
- **Process Manager** — Top processes, search, and safe PID termination
- **Disk Tools** — Partition usage and disk I/O stats
- **Network Tools** — Interfaces, ping, and listening ports
- **Service Manager** — Inspect and control `systemd` services
- **Package Manager** — Update, upgrade, search, and clean (`pacman`, `apt`, `dnf`, `zypper`)
- **Backup & Restore** — Compressed `.tar.gz` backups
- **Security Tools** — Firewall status, open ports, failed SSH logins, and quick audit
- **System & Power** — `journalctl` logs, cache cleanup, restart, and shutdown

## Setup & Usage

```bash
pip install -r requirements.txt
python main.py
```

> **Tip:** Use a [Nerd Font](https://www.nerdfonts.com/) in your terminal for crisp icons.

## Project Structure

```text
├── main.py              # Dashboard & menu router
├── src/
│   ├── core/            # Icons, UI helpers, command runner, package manager detection
│   └── features/        # Modular feature handlers
└── tests/               # Unit tests (run with pytest)
```

## License

MIT — see [LICENSE](LICENSE).
