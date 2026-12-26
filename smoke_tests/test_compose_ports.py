"""Database ports must stay on loopback: the example passwords are public."""
import re
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
PORTS = re.compile(r'^\s*-\s*"([^"]*\$\{\w+_PORT\}:\d+)"', re.M)


@pytest.mark.parametrize('name', ['docker-compose.yml', 'docker-compose.example'])
def test_db_echo_bot_ports_are_published_on_loopback(name):
    ports = PORTS.findall((ROOT / 'db_echo_bot' / name).read_text(encoding='utf-8'))
    assert len(ports) == 3
    assert all(port.startswith('127.0.0.1:') for port in ports), ports
