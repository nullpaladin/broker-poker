"""Start a process so that it and everything it starts (the scraper's browser) can be killed together,
even after the process itself has exited.

POSIX uses a process group. Windows has no equivalent that outlives the parent (``taskkill /T`` cannot
walk the tree of a process that has exited), so the process is put in a Job Object, which its children
join automatically."""

from __future__ import annotations

import os
import signal
import subprocess

_WINDOWS = os.name == "nt"

if _WINDOWS:
    import ctypes
    from ctypes import wintypes

    _JOB_OBJECT_LIMIT_KILL_ON_JOB_CLOSE = 0x2000
    _EXTENDED_LIMIT_INFORMATION_CLASS = 9
    _CREATE_NEW_PROCESS_GROUP = 0x00000200

    class _BasicLimitInformation(ctypes.Structure):
        _fields_ = [
            ("PerProcessUserTimeLimit", wintypes.LARGE_INTEGER),
            ("PerJobUserTimeLimit", wintypes.LARGE_INTEGER),
            ("LimitFlags", wintypes.DWORD),
            ("MinimumWorkingSetSize", ctypes.c_size_t),
            ("MaximumWorkingSetSize", ctypes.c_size_t),
            ("ActiveProcessLimit", wintypes.DWORD),
            ("Affinity", ctypes.c_size_t),
            ("PriorityClass", wintypes.DWORD),
            ("SchedulingClass", wintypes.DWORD),
        ]

    class _IoCounters(ctypes.Structure):
        _fields_ = [
            (name, ctypes.c_ulonglong)
            for name in (
                "ReadOperationCount",
                "WriteOperationCount",
                "OtherOperationCount",
                "ReadTransferCount",
                "WriteTransferCount",
                "OtherTransferCount",
            )
        ]

    class _ExtendedLimitInformation(ctypes.Structure):
        _fields_ = [
            ("BasicLimitInformation", _BasicLimitInformation),
            ("IoInfo", _IoCounters),
            ("ProcessMemoryLimit", ctypes.c_size_t),
            ("JobMemoryLimit", ctypes.c_size_t),
            ("PeakProcessMemoryUsed", ctypes.c_size_t),
            ("PeakJobMemoryUsed", ctypes.c_size_t),
        ]

    _kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
    _kernel32.CreateJobObjectW.restype = wintypes.HANDLE
    _kernel32.CreateJobObjectW.argtypes = [wintypes.LPVOID, wintypes.LPCWSTR]
    _kernel32.SetInformationJobObject.argtypes = [wintypes.HANDLE, ctypes.c_int, wintypes.LPVOID, wintypes.DWORD]
    _kernel32.AssignProcessToJobObject.argtypes = [wintypes.HANDLE, wintypes.HANDLE]
    _kernel32.TerminateJobObject.argtypes = [wintypes.HANDLE, wintypes.UINT]
    _kernel32.CloseHandle.argtypes = [wintypes.HANDLE]


class ProcessTree:
    """``tree.process`` is the Popen; ``tree.kill()`` ends it and all its descendants (safe to repeat)."""

    def __init__(self, command: list[str], **popen_kwargs):
        self._job = None
        if _WINDOWS:
            self.process = subprocess.Popen(command, creationflags=_CREATE_NEW_PROCESS_GROUP, **popen_kwargs)
            self._job = self._create_job()
        else:
            self.process = subprocess.Popen(command, start_new_session=True, **popen_kwargs)

    def _create_job(self):
        job = _kernel32.CreateJobObjectW(None, None)
        if not job:
            return None
        limits = _ExtendedLimitInformation()
        # also ends the browsers if the app itself is closed
        limits.BasicLimitInformation.LimitFlags = _JOB_OBJECT_LIMIT_KILL_ON_JOB_CLOSE
        if _kernel32.SetInformationJobObject(
            job, _EXTENDED_LIMIT_INFORMATION_CLASS, ctypes.byref(limits), ctypes.sizeof(limits)
        ) and _kernel32.AssignProcessToJobObject(job, int(self.process._handle)):
            return job
        _kernel32.CloseHandle(job)
        return None

    def kill(self) -> None:
        if not _WINDOWS:
            try:
                os.killpg(self.process.pid, signal.SIGKILL)
            except OSError:
                pass
        elif self._job:
            _kernel32.TerminateJobObject(self._job, 1)
            _kernel32.CloseHandle(self._job)
            self._job = None
        else:  # no job object: best effort, only works while the process is still alive
            subprocess.run(["taskkill", "/F", "/T", "/PID", str(self.process.pid)], capture_output=True)
