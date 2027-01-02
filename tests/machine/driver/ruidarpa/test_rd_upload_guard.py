import os
import subprocess
import sys
from pathlib import Path

import pytest

from rayforge.machine.driver.ruidarpa.rd_upload_guard import (
    UploadGuard,
    UploadGuardError,
)


def test_uncertain_upload_survives_driver_and_guard_replacement(tmp_path):
    guard = UploadGuard(tmp_path)
    owner = object()
    token = guard.connect(owner)
    guard.begin(owner, token, "192.0.2.1", "TEST")
    guard.finish(owner, safe=False)
    guard.disconnect(owner)

    restarted = UploadGuard(tmp_path)
    snapshot = restarted.recovery_snapshot()
    assert snapshot is not None
    details = restarted.recovery_details(snapshot)
    assert details["host"] == "192.0.2.1"
    assert details["filename"] == "TEST"
    with pytest.raises(UploadGuardError, match="recovery"):
        restarted.connect(object())
    restarted.recover(snapshot)
    new_owner = object()
    restarted.connect(new_owner)
    restarted.disconnect(new_owner)


def test_success_removes_marker_and_allows_reconnect(tmp_path):
    guard = UploadGuard(tmp_path)
    owner = object()
    token = guard.connect(owner)
    guard.begin(owner, token, "192.0.2.1", "TEST")
    guard.finish(owner, safe=True)
    assert guard.recovery_snapshot() is None
    guard.disconnect(owner)

    restarted = UploadGuard(tmp_path)
    restarted.connect(owner)
    restarted.disconnect(owner)


def test_other_connections_and_recovery_are_blocked_during_upload(tmp_path):
    guard = UploadGuard(tmp_path)
    owner, other = object(), object()
    token = guard.connect(owner)
    guard.connect(other)
    with pytest.raises(UploadGuardError, match="other Ruida"):
        guard.begin(owner, token, "192.0.2.1", "TEST")
    guard.disconnect(other)
    guard.begin(owner, token, "192.0.2.1", "TEST")
    with pytest.raises(UploadGuardError, match="recovery"):
        guard.connect(other)
    guard.disconnect(owner)
    snapshot = guard.recovery_snapshot()
    assert snapshot is not None
    with pytest.raises(UploadGuardError, match="Disconnect"):
        guard.recover(snapshot)
    guard.finish(owner, safe=False)
    guard.recover(snapshot)


def test_another_guard_cannot_connect_or_clear_live_upload(tmp_path):
    first, second = UploadGuard(tmp_path), UploadGuard(tmp_path)
    owner = object()
    token = first.connect(owner)
    first.begin(owner, token, "192.0.2.1", "TEST")
    snapshot = first.recovery_snapshot()
    assert snapshot is not None
    with pytest.raises(UploadGuardError, match="Another Rayforge process"):
        second.connect(object())
    with pytest.raises(UploadGuardError, match="Another Rayforge process"):
        second.recover(snapshot)
    first.finish(owner, safe=False)
    first.disconnect(owner)
    second.recover(snapshot)


def test_another_process_cannot_connect_or_clear_live_upload(tmp_path):
    guard = UploadGuard(tmp_path)
    owner = object()
    token = guard.connect(owner)
    guard.begin(owner, token, "192.0.2.1", "TEST")
    snapshot = guard.recovery_snapshot()
    assert snapshot is not None
    script = """
import sys
from pathlib import Path
from rayforge.machine.driver.ruidarpa.rd_upload_guard import (
    UploadGuard, UploadGuardError,
)
guard = UploadGuard(Path(sys.argv[1]))
for action in (lambda: guard.connect(object()),
               lambda: guard.recover(guard.recovery_snapshot())):
    try:
        action()
    except UploadGuardError:
        continue
    raise SystemExit("another process bypassed the upload lock")
"""
    env = os.environ.copy()
    env["RAYFORGE_CONFIG_DIR"] = str(tmp_path / "child-config")
    env["PYTHONPATH"] = str(Path(__file__).parents[4])
    try:
        result = subprocess.run(
            [sys.executable, "-c", script, str(tmp_path)],
            capture_output=True,
            text=True,
            env=env,
            timeout=15,
            check=False,
        )
        assert result.returncode == 0, result.stderr
    finally:
        guard.finish(owner, safe=False)
        guard.disconnect(owner)
        guard.recover(snapshot)


def test_reconnected_owner_cannot_use_an_old_session_token(tmp_path):
    guard = UploadGuard(tmp_path)
    owner = object()
    old_token = guard.connect(owner)
    guard.disconnect(owner)
    guard.connect(owner)
    with pytest.raises(UploadGuardError, match="session has changed"):
        guard.begin(owner, old_token, "192.0.2.1", "TEST")
    guard.disconnect(owner)


def test_stale_recovery_confirmation_cannot_clear_a_new_marker(tmp_path):
    guard = UploadGuard(tmp_path)
    owner = object()
    token = guard.connect(owner)
    guard.begin(owner, token, "192.0.2.1", "TEST")
    stale = guard.recovery_snapshot()
    assert stale is not None
    guard.finish(owner, safe=True)
    guard.begin(owner, token, "192.0.2.1", "TEST")
    guard.finish(owner, safe=False)
    guard.disconnect(owner)
    with pytest.raises(UploadGuardError, match="changed"):
        guard.recover(stale)
    current = guard.recovery_snapshot()
    assert current is not None
    guard.recover(current)
