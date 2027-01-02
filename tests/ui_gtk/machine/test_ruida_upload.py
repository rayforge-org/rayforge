import asyncio
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import AsyncMock, MagicMock, patch

import pytest

from rayforge.machine.driver.ruidarpa.rd_upload_guard import UploadGuard
from rayforge.ui_gtk.machine import ruida_upload


def test_upload_requires_confirmation_and_same_session():
    win = MagicMock()
    machine = MagicMock()
    driver = MagicMock()
    target = ("192.0.2.1", object())
    driver.upload_target.return_value = target
    machine.driver = driver
    machine.has_controller = True
    context = SimpleNamespace(config=SimpleNamespace(machine=machine))

    with (
        patch.object(ruida_upload.Adw, "AlertDialog") as dialog_class,
        patch.object(ruida_upload.Gtk, "Box"),
        patch.object(ruida_upload.Gtk, "Entry") as entry_class,
        patch.object(ruida_upload.Gtk, "CheckButton") as check_class,
        patch.object(ruida_upload.Gtk, "Label"),
        patch.object(ruida_upload, "get_context", return_value=context),
        patch.object(ruida_upload.task_mgr, "add_coroutine") as add,
    ):
        entry_class.return_value.get_text.return_value = "TEST"
        check = check_class.return_value
        check.get_active.return_value = False
        ruida_upload._confirm_upload(
            win, machine, driver, target, Path("job.rd")
        )
        dialog = dialog_class.return_value
        response = dialog.connect.call_args.args[1]
        response(dialog, "cancel")
        response(dialog, "upload")
        add.assert_not_called()

        check.get_active.return_value = True
        driver.upload_target.return_value = ("192.0.2.1", object())
        response(dialog, "upload")
        add.assert_not_called()

        driver.upload_target.return_value = target
        response(dialog, "upload")
        add.assert_called_once()


def test_recovery_requires_explicit_confirmation(monkeypatch):
    guard = MagicMock()
    guard.recovery_snapshot.return_value = b"marker"
    guard.recovery_details.return_value = {
        "host": "192.0.2.1",
        "filename": "TEST",
    }
    monkeypatch.setattr(ruida_upload, "upload_guard", guard)
    context = SimpleNamespace(machine_mgr=SimpleNamespace(machines={}))
    with (
        patch.object(ruida_upload.Adw, "AlertDialog") as dialog_class,
        patch.object(ruida_upload, "get_context", return_value=context),
        patch.object(ruida_upload.task_mgr, "add_coroutine") as add,
    ):
        ruida_upload.show_recovery_dialog(MagicMock())
        dialog = dialog_class.return_value
        response = dialog.connect.call_args.args[1]
        response(dialog, "cancel")
        add.assert_not_called()
        response(dialog, "recover")
        assert add.call_args.args[-1] == b"marker"


def test_disconnect_requires_idle_confirmation(monkeypatch):
    machine = MagicMock()
    machine.driver = MagicMock(spec=ruida_upload.RuidaRPAAdapter)
    context = SimpleNamespace(config=SimpleNamespace(machine=machine))
    monkeypatch.setattr(ruida_upload, "get_context", lambda: context)
    with (
        patch.object(ruida_upload.Adw, "AlertDialog") as dialog_class,
        patch.object(ruida_upload.task_mgr, "add_coroutine") as add,
    ):
        ruida_upload.show_disconnect_dialog(MagicMock())
        dialog = dialog_class.return_value
        response = dialog.connect.call_args.args[1]
        response(dialog, "cancel")
        add.assert_not_called()
        response(dialog, "disconnect")
        add.assert_called_once()


@pytest.mark.asyncio
async def test_disconnect_refuses_during_upload(monkeypatch):
    machine = MagicMock()
    driver = MagicMock()
    driver.cleanup = AsyncMock()
    machine.driver = driver
    machine.has_controller = True
    guard = MagicMock()
    guard.upload_active.return_value = True
    monkeypatch.setattr(ruida_upload, "upload_guard", guard)
    monkeypatch.setattr(
        ruida_upload.task_mgr, "schedule_on_main_thread", MagicMock()
    )
    with pytest.raises(RuntimeError, match="upload to finish"):
        await ruida_upload._disconnect(None, MagicMock(), machine, driver)
    driver.cleanup.assert_not_awaited()


@pytest.mark.asyncio
async def test_disconnect_releases_session_without_auto_reconnect(monkeypatch):
    machine = MagicMock()
    driver = MagicMock()
    driver.cleanup = AsyncMock()
    machine.driver = driver
    machine.has_controller = True
    guard = MagicMock()
    guard.upload_active.return_value = False
    guard.has_connection.return_value = False
    monkeypatch.setattr(ruida_upload, "upload_guard", guard)
    monkeypatch.setattr(
        ruida_upload.task_mgr, "schedule_on_main_thread", MagicMock()
    )
    await ruida_upload._disconnect(None, MagicMock(), machine, driver)
    driver.cleanup.assert_awaited_once()
    machine.disconnect.assert_not_called()


@pytest.mark.asyncio
async def test_reconnect_rebuilds_disconnected_driver(monkeypatch):
    machine = MagicMock()
    driver = MagicMock()
    machine.driver = driver
    machine.has_controller = True
    machine.controller.rebuild_driver = AsyncMock()
    machine.connect = AsyncMock()
    guard = MagicMock()
    guard.requires_recovery.return_value = False
    monkeypatch.setattr(ruida_upload, "upload_guard", guard)
    monkeypatch.setattr(
        ruida_upload.task_mgr, "schedule_on_main_thread", MagicMock()
    )
    await ruida_upload._reconnect(None, MagicMock(), machine, driver)
    machine.controller.rebuild_driver.assert_awaited_once()
    machine.connect.assert_awaited_once()


@pytest.mark.asyncio
async def test_cancel_waits_for_inflight_upload(tmp_path, monkeypatch):
    machine = MagicMock()
    driver = MagicMock()
    machine.driver = driver
    machine.has_controller = True
    context = SimpleNamespace(config=SimpleNamespace(machine=machine))
    monkeypatch.setattr(ruida_upload, "get_context", lambda: context)
    started, finish = asyncio.Event(), asyncio.Event()

    async def upload(*args):
        started.set()
        await finish.wait()

    async def on_main(function, *args):
        return function(*args)

    driver.upload_named_file = AsyncMock(side_effect=upload)
    monkeypatch.setattr(ruida_upload.task_mgr, "run_on_main_thread", on_main)
    monkeypatch.setattr(
        ruida_upload.task_mgr, "schedule_on_main_thread", MagicMock()
    )
    path = tmp_path / "job.rd"
    path.write_bytes(b"test")
    task = asyncio.create_task(
        ruida_upload._upload(
            None,
            MagicMock(),
            machine,
            driver,
            ("192.0.2.1", object()),
            path,
            "TEST",
        )
    )
    await started.wait()
    task.cancel()
    await asyncio.sleep(0)
    assert not task.done()
    task.cancel()
    await asyncio.sleep(0)
    assert not task.done()
    finish.set()
    with pytest.raises(asyncio.CancelledError):
        await task
    driver.upload_named_file.assert_awaited_once()


@pytest.mark.asyncio
@pytest.mark.parametrize("still_uploading", [True, False])
async def test_failed_upload_disconnects_only_if_none_is_active(
    tmp_path, monkeypatch, still_uploading
):
    guard = UploadGuard(tmp_path)
    owner = object()
    guard.begin(owner, guard.connect(owner), "192.0.2.1", "FIRST")
    if not still_uploading:
        guard.finish(owner, safe=False)
    machine = MagicMock()
    machine.disconnect = AsyncMock()
    machine.has_controller = True
    driver = machine.driver
    driver.upload_named_file = AsyncMock(side_effect=RuntimeError("no"))
    context = SimpleNamespace(config=SimpleNamespace(machine=machine))

    async def on_main(function, *args):
        return function(*args)

    schedule = MagicMock()
    monkeypatch.setattr(ruida_upload, "upload_guard", guard)
    monkeypatch.setattr(ruida_upload, "get_context", lambda: context)
    monkeypatch.setattr(ruida_upload.task_mgr, "run_on_main_thread", on_main)
    monkeypatch.setattr(
        ruida_upload.task_mgr, "schedule_on_main_thread", schedule
    )
    path = tmp_path / "job.rd"
    path.write_bytes(b"test")

    with pytest.raises(RuntimeError, match="no"):
        await ruida_upload._upload(
            None,
            MagicMock(),
            machine,
            driver,
            ("192.0.2.1", object()),
            path,
            "SECOND",
        )

    assert machine.disconnect.await_count == (0 if still_uploading else 1)
    message = schedule.call_args.args[-1]
    assert ("Recovery is required" in message) is not still_uploading


@pytest.mark.asyncio
async def test_recovery_refuses_during_upload(tmp_path, monkeypatch):
    guard = UploadGuard(tmp_path)
    owner = object()
    guard.begin(owner, guard.connect(owner), "192.0.2.1", "FIRST")
    machine = MagicMock()
    machine.disconnect = AsyncMock()
    monkeypatch.setattr(ruida_upload, "upload_guard", guard)
    monkeypatch.setattr(
        ruida_upload.task_mgr, "schedule_on_main_thread", MagicMock()
    )
    snapshot = guard.recovery_snapshot()
    assert snapshot is not None

    with pytest.raises(RuntimeError, match="upload to finish"):
        await ruida_upload._recover(None, MagicMock(), [machine], snapshot)

    machine.disconnect.assert_not_awaited()


@pytest.mark.asyncio
async def test_cancel_before_file_read_does_not_start_upload(monkeypatch):
    machine = MagicMock()
    driver = MagicMock()
    driver.upload_named_file = AsyncMock()
    started = asyncio.Event()

    async def read_file(*args):
        started.set()
        await asyncio.Event().wait()

    monkeypatch.setattr(ruida_upload.asyncio, "to_thread", read_file)
    task = asyncio.create_task(
        ruida_upload._upload(
            None,
            MagicMock(),
            machine,
            driver,
            ("192.0.2.1", object()),
            Path("job.rd"),
            "TEST",
        )
    )
    await started.wait()
    task.cancel()
    with pytest.raises(asyncio.CancelledError):
        await task
    driver.upload_named_file.assert_not_awaited()
