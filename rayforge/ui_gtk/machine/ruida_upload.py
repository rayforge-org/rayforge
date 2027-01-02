"""Experimental named RD upload and recovery dialogs."""

import asyncio
import logging
from gettext import gettext as _
from pathlib import Path
from typing import TYPE_CHECKING

from gi.repository import Adw, Gio, GLib, Gtk

from rayforge.context import get_context
from rayforge.machine.driver.ruidarpa.rd_upload_guard import (
    UploadGuardError,
    upload_guard,
)
from rayforge.machine.driver.ruidarpa.rpa_adapter import RuidaRPAAdapter
from rayforge.shared.tasker import task_mgr
from rayforge.ui_gtk.shared.gtk import report_dialog_error

if TYPE_CHECKING:
    from rayforge.machine.models.machine import Machine
    from rayforge.ui_gtk.mainwindow import MainWindow

logger = logging.getLogger(__name__)


def _notify(win: "MainWindow", message: str) -> None:
    win._on_editor_notification(win, message, persistent=True)


def show_disconnect_dialog(win: "MainWindow") -> None:
    machine = get_context().config.machine
    if not machine or not isinstance(machine.driver, RuidaRPAAdapter):
        _notify(win, _("Select a Ruida machine first."))
        return
    driver = machine.driver
    warning = Adw.AlertDialog(
        heading=_("Disconnect Ruida machine?"),
        body=_(
            "Disconnecting {machine} stops monitoring and does not stop "
            "a running job. Only disconnect when the controller is idle. "
            "Do not disconnect during an upload. Use Reconnect Ruida to "
            "restore the connection."
        ).format(machine=machine.name),
    )
    warning.add_response("cancel", _("Cancel"))
    warning.add_response("disconnect", _("Disconnect"))
    warning.set_default_response("cancel")
    warning.set_close_response("cancel")
    warning.set_response_appearance(
        "disconnect", Adw.ResponseAppearance.DESTRUCTIVE
    )

    def response(_dialog, response_id):
        if response_id == "disconnect":
            task_mgr.add_coroutine(_disconnect, win, machine, driver)

    warning.connect("response", response)
    warning.present(win)


async def _disconnect(
    _ctx, win: "MainWindow", machine: "Machine", driver: RuidaRPAAdapter
) -> None:
    try:
        if not machine.has_controller or machine.driver is not driver:
            raise RuntimeError(
                _("The selected machine or connection changed.")
            )
        if upload_guard.upload_active():
            raise RuntimeError(_("Wait for the Ruida upload to finish."))
        await driver.cleanup()
        if upload_guard.has_connection(driver):
            raise RuntimeError(
                _(
                    "The connection could not be safely stopped; "
                    "restart Rayforge."
                )
            )
    except Exception as exc:
        logger.exception("Could not disconnect Ruida machine")
        task_mgr.schedule_on_main_thread(
            _notify, win, _("Disconnect failed: {error}").format(error=exc)
        )
        raise
    task_mgr.schedule_on_main_thread(
        _notify, win, _("Ruida machine disconnected.")
    )


def reconnect_ruida(win: "MainWindow") -> None:
    machine = get_context().config.machine
    if not machine or not isinstance(machine.driver, RuidaRPAAdapter):
        _notify(win, _("Select a Ruida machine first."))
        return
    task_mgr.add_coroutine(_reconnect, win, machine, machine.driver)


async def _reconnect(
    _ctx, win: "MainWindow", machine: "Machine", driver: RuidaRPAAdapter
) -> None:
    try:
        if not machine.has_controller or machine.driver is not driver:
            raise RuntimeError(
                _("The selected machine or connection changed.")
            )
        if upload_guard.requires_recovery():
            raise RuntimeError(_("A Ruida upload requires recovery."))
        await machine.controller.rebuild_driver()
        await machine.connect()
    except Exception as exc:
        logger.exception("Could not reconnect Ruida machine")
        task_mgr.schedule_on_main_thread(
            _notify, win, _("Reconnect failed: {error}").format(error=exc)
        )
        raise
    task_mgr.schedule_on_main_thread(
        _notify, win, _("Ruida reconnection requested.")
    )


def show_upload_dialog(win: "MainWindow") -> None:
    machine = get_context().config.machine
    if not machine or not isinstance(machine.driver, RuidaRPAAdapter):
        _notify(win, _("Select a connected Ruida machine first."))
        return
    driver = machine.driver
    target = driver.upload_target()
    if target is None:
        _notify(win, _("RD upload requires a connected direct UDP machine."))
        return

    dialog = Gtk.FileDialog.new()
    dialog.set_title(_("Select a Ruida RD file"))
    filters = Gio.ListStore.new(Gtk.FileFilter)
    rd_filter = Gtk.FileFilter()
    rd_filter.set_name(_("Ruida RD files"))
    rd_filter.add_pattern("*.rd")
    filters.append(rd_filter)
    dialog.set_filters(filters)
    dialog.set_default_filter(rd_filter)

    def selected(dialog, result, _data):
        try:
            file = dialog.open_finish(result)
            if not file:
                return
            path = file.get_path()
            if not path:
                raise ValueError(_("The selected file is not a local path."))
        except GLib.Error as exc:
            if report_dialog_error("Opening Ruida RD", exc):
                _notify(
                    win,
                    _("Could not select RD file: {error}").format(
                        error=exc.message
                    ),
                )
            return
        except ValueError as exc:
            _notify(win, str(exc))
            return
        _confirm_upload(win, machine, driver, target, Path(path))

    dialog.open(win, None, selected, None)


def _confirm_upload(
    win: "MainWindow",
    machine: "Machine",
    driver: RuidaRPAAdapter,
    target: tuple[str, object],
    path: Path,
) -> None:
    warning = Adw.AlertDialog(
        heading=_("Experimental Ruida upload"),
        body=_(
            "File: {file}\nMachine: {machine}\nAddress: {host}\n\n"
            "The controller may start unexpectedly or overwrite a file. "
            "This feature has not been verified on a controller. Uploading "
            "does not fix frame-size errors and cannot be safely canceled "
            "once started."
        ).format(file=path.name, machine=machine.name, host=target[0]),
    )
    warning.add_response("cancel", _("Cancel"))
    warning.add_response("upload", _("Upload"))
    warning.set_default_response("cancel")
    warning.set_close_response("cancel")
    warning.set_response_appearance(
        "upload", Adw.ResponseAppearance.DESTRUCTIVE
    )
    warning.set_response_enabled("upload", False)

    box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=12)
    entry = Gtk.Entry()
    entry.set_placeholder_text(
        _("Unused controller name (1–9 ASCII characters)")
    )
    entry.set_max_length(9)
    check = Gtk.CheckButton()
    check.set_child(
        Gtk.Label(
            label=_(
                "I verified that the controller is idle, this name is unused, "
                "and manufacturer-approved motion and emission safeguards "
                "are in place."
            ),
            wrap=True,
            xalign=0,
        ),
    )
    box.append(entry)
    box.append(check)
    warning.set_extra_child(box)

    def confirmed():
        name = entry.get_text()
        valid = 1 <= len(name) <= 9 and all(
            32 <= ord(char) <= 126 for char in name
        )
        return valid and check.get_active()

    def update(*_args):
        warning.set_response_enabled("upload", confirmed())

    entry.connect("changed", update)
    check.connect("toggled", update)

    def response(_dialog, response_id):
        if response_id != "upload" or not confirmed():
            return
        if (
            get_context().config.machine is not machine
            or not machine.has_controller
            or machine.driver is not driver
            or driver.upload_target() != target
        ):
            _notify(win, _("The selected machine or connection changed."))
            return
        task_mgr.add_coroutine(
            _upload, win, machine, driver, target, path, entry.get_text()
        )

    warning.connect("response", response)
    warning.present(win)


async def _upload(
    _ctx,
    win: "MainWindow",
    machine: "Machine",
    driver: RuidaRPAAdapter,
    target: tuple[str, object],
    path: Path,
    filename: str,
) -> None:
    canceled = False
    try:
        data = await asyncio.to_thread(path.read_bytes)
        current = await task_mgr.run_on_main_thread(
            lambda: (
                get_context().config.machine is machine
                and machine.has_controller
                and machine.driver is driver
            )
        )
        if not current:
            raise RuntimeError(
                _("The selected machine or connection changed.")
            )
        operation = asyncio.create_task(
            driver.upload_named_file(target, filename, data)
        )
        while True:
            try:
                await asyncio.shield(operation)
                break
            except asyncio.CancelledError:
                if operation.cancelled():
                    raise
                canceled = True
    except Exception as exc:
        logger.exception("Ruida RD upload failed")
        disconnect_error = False
        try:
            # A live upload also has a marker; disconnecting would abort it.
            recovery_required = upload_guard.recovery_pending()
        except OSError:
            logger.exception("Could not check the Ruida recovery marker")
            recovery_required = True
        if (
            recovery_required
            and machine.has_controller
            and machine.driver is driver
        ):
            try:
                await machine.disconnect()
            except Exception:
                disconnect_error = True
                logger.exception(
                    "Could not disconnect after RD upload failure"
                )
        message = _("RD upload failed: {error}").format(error=exc)
        if recovery_required:
            message += _(
                " Recovery is required; inspect the controller and use "
                "Machine → Recover Ruida Upload."
            )
        if disconnect_error:
            message += _(
                " Disconnect failed; restart Rayforge before recovery."
            )
        task_mgr.schedule_on_main_thread(_notify, win, message)
        raise
    else:
        message = _(
            "RD upload finished. Check the controller before starting "
            "the file."
        )
        if canceled:
            message = _(
                "The upload finished despite cancellation. Check the "
                "controller before starting the file."
            )
        task_mgr.schedule_on_main_thread(_notify, win, message)
    if canceled:
        raise asyncio.CancelledError


def show_recovery_dialog(win: "MainWindow") -> None:
    try:
        snapshot = upload_guard.recovery_snapshot()
    except OSError as exc:
        logger.exception("Cannot read Ruida recovery marker")
        _notify(
            win, _("Cannot read recovery marker: {error}").format(error=exc)
        )
        return
    if snapshot is None:
        _notify(win, _("No Ruida upload recovery is required."))
        return
    try:
        details = upload_guard.recovery_details(snapshot)
        target = _("{host}, controller file {filename}").format(**details)
    except (ValueError, UploadGuardError) as exc:
        logger.warning("Cannot read Ruida recovery details: %s", exc)
        target = _(
            "Unknown controller; the recovery marker could not be read."
        )

    warning = Adw.AlertDialog(
        heading=_("Recover interrupted Ruida upload"),
        body=_(
            "Affected upload: {target}\n\n"
            "Disconnect or secure the laser using the manufacturer's "
            "instructions. Inspect the controller, queued jobs, and stored "
            "files. An interrupted upload may have started or overwritten "
            "a file. Only clear recovery after the controller is known safe "
            "and idle. Other software is not blocked by this guard."
        ).format(target=target),
    )
    warning.add_response("cancel", _("Cancel"))
    warning.add_response("recover", _("I verified the controller is safe"))
    warning.set_default_response("cancel")
    warning.set_close_response("cancel")
    warning.set_response_appearance(
        "recover", Adw.ResponseAppearance.DESTRUCTIVE
    )

    def response(_dialog, response_id):
        if response_id == "recover":
            machines = [
                machine
                for machine in get_context().machine_mgr.machines.values()
                if machine.has_controller
                and isinstance(machine.driver, RuidaRPAAdapter)
            ]
            task_mgr.add_coroutine(_recover, win, machines, snapshot)

    warning.connect("response", response)
    warning.present(win)


async def _recover(
    _ctx, win: "MainWindow", machines: list["Machine"], snapshot: bytes
) -> None:
    try:
        if upload_guard.upload_active():
            raise RuntimeError(_("Wait for the Ruida upload to finish."))
        for machine in machines:
            await machine.disconnect()
        await asyncio.to_thread(upload_guard.recover, snapshot)
    except (OSError, RuntimeError) as exc:
        logger.exception("Ruida upload recovery failed")
        task_mgr.schedule_on_main_thread(
            _notify, win, _("Recovery failed: {error}").format(error=exc)
        )
        raise
    task_mgr.schedule_on_main_thread(
        _notify, win, _("Ruida upload recovery cleared.")
    )
