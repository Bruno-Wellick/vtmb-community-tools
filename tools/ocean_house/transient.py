"""Opt-in Linux handoff to an isolated renderer. No installation paths."""

from contextlib import contextmanager
from dataclasses import dataclass
import os
import sys

from modules.ocean_house.remix import StairAnchor, build_stair_layer


@dataclass(frozen=True, repr=False)
class StairPreview:
    """Keep anchors private and expose only a single anonymous file when enabled."""

    left: StairAnchor
    right: StairAnchor
    runtime: str

    def preview(self):
        return build_stair_layer(self.left, self.right, runtime=self.runtime)

    @contextmanager
    def activate(self, *, enabled=False):
        """Yield a sealed file descriptor for a child process, or None when off.

        The caller must wait for that process and discard its temporary mount
        inside this context. Closing a descriptor cannot revoke a child's copy.
        """
        if type(enabled) is not bool:
            raise ValueError("Explicit boolean opt-in required.")
        if not enabled:
            yield None
            return

        data = self.preview()
        if sys.platform != "linux" or not hasattr(os, "memfd_create"):
            raise OSError("Temporary activation requires Linux memfd support.")
        import fcntl

        # Some standalone CPython builds omit the names. Linux UAPI
        # linux/fcntl.h defines the same commands and bits for memfd.
        add = getattr(fcntl, "F_ADD_SEALS", 1033)
        get = getattr(fcntl, "F_GET_SEALS", 1034)
        seals = (getattr(fcntl, "F_SEAL_WRITE", 8) | getattr(fcntl, "F_SEAL_GROW", 4)
                 | getattr(fcntl, "F_SEAL_SHRINK", 2) | getattr(fcntl, "F_SEAL_SEAL", 1))
        fd = os.memfd_create("stair-lights", os.MFD_CLOEXEC | os.MFD_ALLOW_SEALING)
        try:
            if os.write(fd, data) != len(data):
                raise OSError("Incomplete temporary layer.")
            fcntl.fcntl(fd, add, seals)
            if (fcntl.fcntl(fd, get) & seals) != seals:
                raise OSError("The layer could not be sealed.")
            os.lseek(fd, 0, os.SEEK_SET)
            if os.pread(fd, len(data) + 1, 0) != data:
                raise OSError("Temporary layer verification failed.")
            yield fd
        finally:
            os.close(fd)
