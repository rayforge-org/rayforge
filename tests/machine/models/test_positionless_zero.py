"""Positionless work-origin zeroing on the machine controller.

Drivers that cannot report a machine position (e.g. OctoPrint) must
still be able to zero axes: the controller falls back to the driver's
positionless zeroing instead of silently doing nothing, and drivers
without that capability keep the old guarded behaviour.
"""

import asyncio

import pytest
from raygeo.ops.axis import Axis

from rayforge.shared.tasker.manager import TaskManager


async def wait_for_tasks_to_finish(task_mgr: TaskManager):
    """Asynchronously waits for the task manager to become idle."""
    if await asyncio.to_thread(task_mgr.wait_until_settled, 2000):
        return
    pytest.fail("Task manager did not become idle in time.")


@pytest.mark.asyncio
async def test_positionless_fallback_without_position(
    machine, mocker, task_mgr: TaskManager
):
    """An unknown position routes the zeroing to the driver's
    positionless implementation instead of the offset path."""
    await wait_for_tasks_to_finish(task_mgr)
    await machine.connect()
    await wait_for_tasks_to_finish(task_mgr)
    machine.active_wcs = "G54"
    machine.device_state.machine_pos = (None, None, None)

    positionless_spy = mocker.patch.object(
        machine.driver,
        "set_work_origin_here_without_position",
        new_callable=mocker.AsyncMock,
    )
    mocker.patch.object(machine.driver, "supports_positionless_zero", True)
    set_wcs_spy = mocker.patch.object(
        machine.driver, "set_wcs_offset", new_callable=mocker.AsyncMock
    )

    await machine.set_work_origin_here(Axis.X | Axis.Z)

    positionless_spy.assert_awaited_once_with(Axis.X | Axis.Z)
    set_wcs_spy.assert_not_called()


@pytest.mark.asyncio
async def test_positionless_fallback_masks_unavailable_axes(
    machine, mocker, task_mgr: TaskManager
):
    """A no-Z machine never asks the driver to zero the Z axis."""
    await wait_for_tasks_to_finish(task_mgr)
    await machine.connect()
    await wait_for_tasks_to_finish(task_mgr)
    machine.active_wcs = "G54"
    machine.device_state.machine_pos = (None, None, None)
    machine.axes.remove_config(Axis.Z)

    positionless_spy = mocker.patch.object(
        machine.driver,
        "set_work_origin_here_without_position",
        new_callable=mocker.AsyncMock,
    )
    mocker.patch.object(machine.driver, "supports_positionless_zero", True)

    await machine.set_work_origin_here(Axis.X | Axis.Y | Axis.Z)

    positionless_spy.assert_awaited_once_with(Axis.X | Axis.Y)


@pytest.mark.asyncio
async def test_unknown_position_without_support_stays_untouched(
    machine, mocker, task_mgr: TaskManager
):
    """Drivers that cannot zero without a position get neither the
    offset nor the positionless call."""
    await wait_for_tasks_to_finish(task_mgr)
    await machine.connect()
    await wait_for_tasks_to_finish(task_mgr)
    machine.active_wcs = "G54"
    machine.device_state.machine_pos = (None, None, None)
    assert machine.driver.supports_positionless_zero is False

    positionless_spy = mocker.patch.object(
        machine.driver,
        "set_work_origin_here_without_position",
        new_callable=mocker.AsyncMock,
    )
    set_wcs_spy = mocker.patch.object(
        machine.driver, "set_wcs_offset", new_callable=mocker.AsyncMock
    )

    await machine.set_work_origin_here(Axis.X | Axis.Y)

    positionless_spy.assert_not_awaited()
    set_wcs_spy.assert_not_called()
