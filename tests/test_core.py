"""Unit tests for TaskMaster core utilities."""

from unittest.mock import patch

from src.core.platform import detect_package_manager
from src.core.runner import run_command


def test_run_command_does_not_mutate_input_list():
    cmd = ["echo", "hello"]
    with patch("src.core.runner.subprocess.run") as mock_run, patch("os.geteuid", return_value=1000):
        run_command(cmd, sudo=True)
        assert cmd == ["echo", "hello"]
        called_cmd = mock_run.call_args.args[0]
        assert called_cmd == ["sudo", "echo", "hello"]


def test_run_command_handles_missing_binary():
    with patch("src.core.runner.subprocess.run", side_effect=FileNotFoundError):
        assert run_command(["nonexistent_tool_xyz"]) is None


def test_detect_package_manager_pacman():
    with patch("platform.system", return_value="Linux"), patch(
        "src.core.platform.has_tool", side_effect=lambda name: name == "pacman"
    ):
        pm = detect_package_manager()
        assert pm is not None
        assert pm.name == "pacman"
