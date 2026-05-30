from __future__ import annotations

import shutil
import subprocess
import time
from pathlib import Path

import pytest

PROJECT_ROOT = Path(__file__).resolve().parents[2]
KAFKA_BOOTSTRAP_SERVERS = "localhost:9092"
COMPOSE_FILE = PROJECT_ROOT / "docker-compose.yml"


def _docker_command() -> list[str]:
    if shutil.which("docker") is None:
        return []

    if subprocess.run(["docker", "ps"], capture_output=True).returncode == 0:
        return ["docker"]

    if shutil.which("sudo") and subprocess.run(
        ["sudo", "docker", "ps"], capture_output=True
    ).returncode == 0:
        return ["sudo", "docker"]

    return ["docker"]


def _docker_available() -> bool:
    return bool(_docker_command())


def _run_compose(*args: str) -> subprocess.CompletedProcess[str]:
    command = [*_docker_command(), "compose", "-f", str(COMPOSE_FILE), *args]
    return subprocess.run(
        command,
        cwd=PROJECT_ROOT,
        check=True,
        capture_output=True,
        text=True,
    )


def _wait_for_kafka(timeout_seconds: int = 120) -> None:
    deadline = time.monotonic() + timeout_seconds
    while time.monotonic() < deadline:
        result = subprocess.run(
            [
                *_docker_command(),
                "compose",
                "-f",
                str(COMPOSE_FILE),
                "ps",
                "--status",
                "running",
                "--services",
            ],
            cwd=PROJECT_ROOT,
            capture_output=True,
            text=True,
        )
        if result.returncode == 0 and "kafka" in result.stdout.split():
            health = subprocess.run(
                [
                    *_docker_command(),
                    "compose",
                    "-f",
                    str(COMPOSE_FILE),
                    "exec",
                    "-T",
                    "kafka",
                    "/opt/kafka/bin/kafka-topics.sh",
                    "--bootstrap-server",
                    "localhost:9092",
                    "--list",
                ],
                cwd=PROJECT_ROOT,
                capture_output=True,
                text=True,
            )
            if health.returncode == 0:
                return
        time.sleep(2)

    raise RuntimeError("Kafka did not become ready in time")


@pytest.fixture(scope="session")
def kafka_bootstrap_servers() -> str:
    if not _docker_available():
        pytest.skip("Docker is not installed")

    _run_compose("up", "-d", "kafka")
    try:
        _wait_for_kafka()
    except RuntimeError:
        _run_compose("logs", "kafka")
        raise

    yield KAFKA_BOOTSTRAP_SERVERS

    _run_compose("down", "-v")
