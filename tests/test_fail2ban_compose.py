"""The fail2ban config mounts must fail the deploy when their source file is not found."""

from pathlib import Path

import yaml

STACK = Path(__file__).resolve().parents[1] / "docker-compose/fail2ban"


def test_config_mounts_never_create_a_missing_source():
    compose = yaml.safe_load((STACK / "compose.yaml").read_text())
    volumes = compose["services"]["fail2ban"]["volumes"]
    mounts = [v for v in volumes if "/defaults/" in str(v)]

    assert len(mounts) == 3
    for mount in mounts:
        assert isinstance(mount, dict), f"short syntax creates a directory for a missing source: {mount}"
        assert mount["bind"]["create_host_path"] is False
        assert mount["read_only"] is True
        assert (STACK / mount["source"]).is_file()
