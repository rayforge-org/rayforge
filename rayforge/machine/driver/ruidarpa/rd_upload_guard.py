"""Persistent, process-coordinated guard for experimental Ruida uploads."""

from __future__ import annotations

import errno
import json
import os
import threading
from gettext import gettext as _
from pathlib import Path
from uuid import uuid4

from rayforge.config import CONFIG_DIR

if os.name == "nt":
    import msvcrt
else:
    import fcntl


class UploadGuardError(RuntimeError):
    pass


class UploadGuard:
    """Keep interrupted uploads quarantined across driver and app restarts."""

    def __init__(self, directory: Path) -> None:
        self._directory = directory
        self._marker = directory / "ruida-upload-recovery.json"
        self._lock_path = directory / "ruida-upload.lock"
        self._mutex = threading.RLock()
        self._lease: int | None = None
        self._connections: dict[object, object] = {}
        self._upload: object | None = None

    def _acquire_lease(self) -> None:
        if self._lease is not None:
            return
        self._directory.mkdir(parents=True, exist_ok=True)
        fd = os.open(self._lock_path, os.O_CREAT | os.O_RDWR, 0o600)
        try:
            if os.name == "nt":
                if os.fstat(fd).st_size == 0:
                    os.write(fd, b"\0")
                os.lseek(fd, 0, os.SEEK_SET)
                msvcrt.locking(fd, msvcrt.LK_NBLCK, 1)
            else:
                fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError as exc:
            os.close(fd)
            if exc.errno in (errno.EACCES, errno.EAGAIN, errno.EDEADLK):
                raise UploadGuardError(
                    _("Another Rayforge process is using Ruida controllers.")
                ) from exc
            raise
        self._lease = fd

    def _release_lease_if_idle(self) -> None:
        if (
            self._lease is not None
            and not self._connections
            and self._upload is None
        ):
            os.close(self._lease)
            self._lease = None

    def _marker_exists(self) -> bool:
        try:
            self._marker.stat()
        except FileNotFoundError:
            return False
        return True

    def _sync_directory(self) -> None:
        if os.name != "nt":
            fd = os.open(self._directory, os.O_RDONLY)
            try:
                os.fsync(fd)
            finally:
                os.close(fd)

    def connect(self, owner: object) -> object:
        with self._mutex:
            self._acquire_lease()
            try:
                if self._upload is not None or self._marker_exists():
                    raise UploadGuardError(
                        _(
                            "A Ruida upload requires recovery before "
                            "connecting."
                        )
                    )
                token = object()
                self._connections[owner] = token
                return token
            finally:
                self._release_lease_if_idle()

    def disconnect(self, owner: object) -> None:
        with self._mutex:
            self._connections.pop(owner, None)
            self._release_lease_if_idle()

    def has_connection(self, owner: object) -> bool:
        with self._mutex:
            return owner in self._connections

    def upload_active(self) -> bool:
        with self._mutex:
            return self._upload is not None

    def begin(
        self, owner: object, token: object, host: str, filename: str
    ) -> None:
        with self._mutex:
            if self._connections.get(owner) is not token:
                raise UploadGuardError(_("The Ruida session has changed."))
            if set(self._connections) != {owner}:
                raise UploadGuardError(
                    _("Disconnect other Ruida machines before uploading.")
                )
            if self._upload is not None:
                raise UploadGuardError(
                    _("A Ruida upload is already in progress.")
                )
            if self._marker_exists():
                raise UploadGuardError(_("A Ruida upload requires recovery."))
            data = json.dumps(
                {"host": host, "filename": filename, "id": uuid4().hex}
            ).encode()
            fd = os.open(
                self._marker, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600
            )
            with os.fdopen(fd, "wb") as file:
                file.write(data)
                file.flush()
                os.fsync(file.fileno())
            self._sync_directory()
            self._upload = owner

    def finish(self, owner: object, safe: bool) -> None:
        with self._mutex:
            if self._upload is not owner:
                raise UploadGuardError(_("The upload reservation was lost."))
            try:
                if safe:
                    self._marker.unlink()
                    self._sync_directory()
            finally:
                self._upload = None
                self._release_lease_if_idle()

    def recovery_snapshot(self) -> bytes | None:
        with self._mutex:
            try:
                return self._marker.read_bytes()
            except FileNotFoundError:
                return None

    @staticmethod
    def recovery_details(snapshot: bytes) -> dict[str, str]:
        details = json.loads(snapshot)
        if not isinstance(details, dict) or not all(
            isinstance(details.get(key), str)
            for key in ("host", "filename", "id")
        ):
            raise UploadGuardError(_("The Ruida recovery marker is invalid."))
        return details

    def requires_recovery(self) -> bool:
        with self._mutex:
            return self._marker_exists()

    def recovery_pending(self) -> bool:
        """Whether a marker was left behind, not owned by a live upload."""
        with self._mutex:
            return self._upload is None and self._marker_exists()

    def recover(self, snapshot: bytes) -> None:
        with self._mutex:
            self._acquire_lease()
            try:
                if self._connections or self._upload is not None:
                    raise UploadGuardError(
                        _("Disconnect all Ruida machines before recovery.")
                    )
                if self._marker.read_bytes() != snapshot:
                    raise UploadGuardError(
                        _("The Ruida recovery marker has changed.")
                    )
                self._marker.unlink()
                self._sync_directory()
            finally:
                self._release_lease_if_idle()


upload_guard = UploadGuard(CONFIG_DIR)
