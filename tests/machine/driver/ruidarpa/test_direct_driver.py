"""
Unit tests for the RpaDirectDriver live-command wrappers.

The wrappers delegate to the wrapped RdDriver and discard the returned
lines, which the driver auto-sends when connected. Calling ``run()`` on
those lines would double-send every live command, so the tests pin
``run`` as never-called and the wrapper return value as None.
"""

import sys
from types import ModuleType
from unittest.mock import Mock

import pytest
from ruida_pa.rpalib.version import __version__
from ruida_pa.ruidadriver.ruida_driver import RdDriver

from rayforge.machine.driver.ruidarpa.rd_upload_guard import UploadGuard
from rayforge.machine.driver.ruidarpa.rpa_direct_driver import RpaDirectDriver

_LIVE_METHODS = [
    ("home", ()),
    ("home_z", ()),
    ("focus_z", ()),
    ("jog_xy_to", (10.0, 20.0)),
    ("jog_x_to", (10.0,)),
    ("jog_y_to", (20.0,)),
    ("jog_xy_rel", (5.0, 5.0)),
    ("jog_x_rel", (5.0,)),
    ("jog_y_rel", (5.0,)),
    ("jog_z_rel", (5.0,)),
    ("jog_u_rel", (5.0,)),
    ("pause", ()),
    ("resume", ()),
    ("stop_job", ()),
    ("reset", ()),
]

_SPEED_METHODS = [
    ("jog_set_xy_speed", (100.0,)),
    ("jog_set_z_speed", (100.0,)),
    ("jog_set_u_speed", (100.0,)),
]


def _direct_driver(connected: bool) -> tuple[RpaDirectDriver, Mock]:
    """Return an RpaDirectDriver wrapping a mock RdDriver."""
    driver = RpaDirectDriver()
    mock_driver = Mock(spec=RdDriver)
    mock_driver.is_connected = connected
    driver._driver = mock_driver
    return driver, mock_driver


def _mock_upload_module(monkeypatch):
    module = ModuleType("ruida_pa.ruidadriver.rd_upload")
    monkeypatch.setattr(module, "prepare_named_upload", Mock(), raising=False)
    monkeypatch.setitem(sys.modules, module.__name__, module)


@pytest.mark.parametrize("uncertain", [False, True])
def test_upload_failure_preserves_marker_only_if_uncertain(
    tmp_path, monkeypatch, uncertain
):
    guard = UploadGuard(tmp_path)
    monkeypatch.setattr(
        "rayforge.machine.driver.ruidarpa.rpa_direct_driver.upload_guard",
        guard,
    )
    _mock_upload_module(monkeypatch)
    driver, wrapped = _direct_driver(connected=True)
    wrapped.upload_named_file = Mock()
    wrapped.upload_recovery_required = uncertain
    wrapped.upload_named_file.side_effect = RuntimeError("upload failed")
    owner = object()
    token = guard.connect(owner)

    with pytest.raises(RuntimeError, match="upload failed"):
        driver.upload_named_file(owner, token, "192.0.2.1", "TEST", b"rd")

    assert (guard.recovery_snapshot() is not None) is uncertain
    wrapped.upload_named_file.assert_called_once_with("TEST", b"rd")
    guard.disconnect(owner)


def test_upload_keeps_marker_until_finished_and_never_starts_job(
    tmp_path, monkeypatch
):
    guard = UploadGuard(tmp_path)
    monkeypatch.setattr(
        "rayforge.machine.driver.ruidarpa.rpa_direct_driver.upload_guard",
        guard,
    )
    _mock_upload_module(monkeypatch)
    driver, wrapped = _direct_driver(connected=True)
    wrapped.upload_named_file = Mock()
    wrapped.upload_recovery_required = False
    owner = object()
    token = guard.connect(owner)

    def upload(filename, data):
        assert guard.recovery_snapshot() is not None

    wrapped.upload_named_file.side_effect = upload
    driver.upload_named_file(owner, token, "192.0.2.1", "TEST", b"rd")
    assert guard.recovery_snapshot() is None
    wrapped.run.assert_not_called()
    wrapped.run_job.assert_not_called()
    guard.disconnect(owner)


def test_upload_requires_named_upload_module(tmp_path, monkeypatch):
    guard = UploadGuard(tmp_path)
    monkeypatch.setattr(
        "rayforge.machine.driver.ruidarpa.rpa_direct_driver.upload_guard",
        guard,
    )
    monkeypatch.setitem(sys.modules, "ruida_pa.ruidadriver.rd_upload", None)
    driver, wrapped = _direct_driver(connected=True)
    wrapped.upload_named_file = Mock()
    wrapped.upload_recovery_required = False
    owner = object()
    token = guard.connect(owner)

    with pytest.raises(
        RuntimeError, match="does not support named RD uploads"
    ):
        driver.upload_named_file(owner, token, "192.0.2.1", "TEST", b"rd")

    wrapped.upload_named_file.assert_not_called()
    assert guard.recovery_snapshot() is None
    guard.disconnect(owner)


def test_upload_failure_without_recovery_status_preserves_marker(
    tmp_path, monkeypatch
):
    guard = UploadGuard(tmp_path)
    monkeypatch.setattr(
        "rayforge.machine.driver.ruidarpa.rpa_direct_driver.upload_guard",
        guard,
    )
    _mock_upload_module(monkeypatch)
    driver, wrapped = _direct_driver(connected=True)
    wrapped.upload_recovery_required = False

    def fail_upload(*args):
        del wrapped.upload_recovery_required
        raise RuntimeError("upload failed")

    wrapped.upload_named_file = Mock(side_effect=fail_upload)
    owner = object()
    token = guard.connect(owner)

    with pytest.raises(RuntimeError, match="upload failed"):
        driver.upload_named_file(owner, token, "192.0.2.1", "TEST", b"rd")

    assert guard.recovery_snapshot() is not None
    guard.disconnect(owner)


class TestLiveWrapperDelegation:
    """Live-command wrappers delegate and never run the returned lines."""

    @pytest.mark.parametrize("method,args", _LIVE_METHODS)
    def test_delegates_and_never_runs_returned_lines(self, method, args):
        """The wrapper calls the RdDriver method and discards its lines."""
        driver, mock_driver = _direct_driver(connected=True)
        mock_method = getattr(mock_driver, method)
        mock_method.return_value = ["SPEED_LASER_1 100.0"]

        result = getattr(driver, method)(*args)

        mock_method.assert_called_once_with(*args)
        mock_driver.run.assert_not_called()
        assert result is None

    @pytest.mark.parametrize("method,args", _LIVE_METHODS)
    def test_raises_when_disconnected(self, method, args):
        """Jog, home, and job-control commands must fail loudly instead
        of silently no-oping.
        """
        driver, _mock_driver = _direct_driver(connected=False)

        with pytest.raises(RuntimeError, match="not connected"):
            getattr(driver, method)(*args)


class TestStartDelegation:
    """RpaDirectDriver.start forwards connection parameters to RdDriver."""

    def test_start_forwards_protocol(self):
        """A protocol argument must reach the wrapped RdDriver."""
        driver = RpaDirectDriver()
        mock_driver = Mock(spec=RdDriver)
        mock_driver.connect.return_value = True
        driver._driver = mock_driver

        result = driver.start("192.168.1.10", None, None, "tcp")

        assert result is True
        mock_driver.connect.assert_called_once_with(
            network_host="192.168.1.10", usb_device=None, protocol="tcp"
        )

    def test_start_omits_protocol_when_none(self):
        """Without a protocol the wrapped driver keeps its previous one."""
        driver = RpaDirectDriver()
        mock_driver = Mock(spec=RdDriver)
        mock_driver.connect.return_value = True
        driver._driver = mock_driver

        driver.start("192.168.1.10", None)

        mock_driver.connect.assert_called_once_with(
            network_host="192.168.1.10", usb_device=None
        )

    def test_start_forwards_magic_and_protocol_together(self):
        """magic and protocol are independent optional kwargs."""
        driver = RpaDirectDriver()
        mock_driver = Mock(spec=RdDriver)
        mock_driver.connect.return_value = True
        driver._driver = mock_driver

        driver.start("192.168.1.10", None, 0x88, "udp")

        mock_driver.connect.assert_called_once_with(
            network_host="192.168.1.10",
            usb_device=None,
            magic=0x88,
            protocol="udp",
        )

    def test_get_version_returns_installed_ruida_pa(self):
        """get_version reflects the locally installed ruida-pa version."""
        driver = RpaDirectDriver()
        assert driver.get_version() == __version__


class TestRequireConnected:
    """_require_connected gates jog/home on a live session."""

    def test_raises_when_disconnected(self):
        """A disconnected driver raises rather than returning None lines."""
        driver, _mock_driver = _direct_driver(connected=False)

        with pytest.raises(RuntimeError, match="not connected"):
            driver._require_connected()

    def test_returns_driver_when_connected(self):
        """A connected driver is returned for direct delegation."""
        driver, mock_driver = _direct_driver(connected=True)

        assert driver._require_connected() is mock_driver


class TestSpeedSetterDelegation:
    """jog_set_*_speed setters delegate without requiring a connection."""

    @pytest.mark.parametrize("method,args", _SPEED_METHODS)
    def test_speed_setter_delegates_while_disconnected(self, method, args):
        """Speed is session-less state, so the setter works disconnected."""
        driver, mock_driver = _direct_driver(connected=False)

        getattr(driver, method)(*args)

        getattr(mock_driver, method).assert_called_once_with(*args)

    @pytest.mark.parametrize("method,args", _SPEED_METHODS)
    def test_speed_setter_never_runs_lines(self, method, args):
        """A speed setter must never touch the script runner."""
        driver, mock_driver = _direct_driver(connected=True)

        getattr(driver, method)(*args)

        mock_driver.run.assert_not_called()


class TestGluescriptProperty:
    """The ``gluescript`` property exposes the wrapped RdDriver."""

    def test_returns_wrapped_driver(self):
        """gluescript must hand back the wrapped RdDriver instance."""
        driver, mock_driver = _direct_driver(connected=True)
        assert driver.gluescript is mock_driver

    def test_creates_driver_on_first_use(self):
        """gluescript must create the RdDriver when none exists yet."""
        driver = RpaDirectDriver()
        assert driver._driver is None
        gs = driver.gluescript
        assert gs is not None
        assert driver._driver is gs


class TestRunJobDelegation:
    """run_job delegates to the connected wrapped driver."""

    def test_delegates_to_wrapped_driver(self):
        """run_job must call the wrapped driver's run_job."""
        driver, mock_driver = _direct_driver(connected=True)
        driver.run_job()
        mock_driver.run_job.assert_called_once_with(None, auto_checksum=False)

    def test_passes_job_and_auto_checksum(self):
        """run_job must forward job lines and auto_checksum."""
        driver, mock_driver = _direct_driver(connected=True)
        driver.run_job(["START_JOB"], auto_checksum=True)
        mock_driver.run_job.assert_called_once_with(
            ["START_JOB"], auto_checksum=True
        )

    def test_raises_when_disconnected(self):
        """run_job must fail loudly when not connected."""
        driver, _mock_driver = _direct_driver(connected=False)
        with pytest.raises(RuntimeError, match="not connected"):
            driver.run_job()
