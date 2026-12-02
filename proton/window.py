"""Native window control.

Windows uses ``pygetwindow``; Linux uses ``xdotool`` (and ``wmctrl`` to maximize)
when installed. When no backend is available a limited ``ProcessWindow`` is used
that can still close the browser, so Proton works everywhere.
"""

import logging
import shutil
import subprocess
import sys
import time
from typing import Optional

log = logging.getLogger("proton.window")


def hide_console() -> None:
    """Hide the console window that started the script (Windows only)."""
    if sys.platform != "win32":
        return
    import ctypes

    hwnd = ctypes.WinDLL("kernel32").GetConsoleWindow()
    if hwnd:
        ctypes.WinDLL("user32").ShowWindow(hwnd, 0)


def can_move_windows() -> bool:
    """``True`` when a backend that can reliably *move* the browser window is available.

    Only Windows (with ``pygetwindow``) is considered reliable: on Linux, Wayland
    sessions cannot be controlled by ``xdotool``.
    """
    if sys.platform != "win32":
        return False
    try:
        import pygetwindow  # noqa: F401
    except ImportError:
        return False
    return True


class Window:
    """Interface shared by all window backends."""

    @property
    def visible(self) -> bool:
        return True

    @property
    def title(self) -> Optional[str]:
        """Current window title, or ``None`` when the backend can't tell."""
        return None

    def close(self) -> None:
        pass

    def activate(self) -> None:
        log.warning("activate() is not supported by this window backend")

    def resize(self, width: int, height: int) -> None:
        log.warning("resize() is not supported by this window backend")

    def move(self, x: int, y: int) -> None:
        log.warning("move() is not supported by this window backend")

    def maximize(self) -> None:
        log.warning("maximize() is not supported by this window backend")

    def minimize(self) -> None:
        log.warning("minimize() is not supported by this window backend")


class ProcessWindow(Window):
    """Fallback backend: only knows the browser process."""

    def __init__(self, process: "subprocess.Popen"):
        self._process = process

    @property
    def visible(self) -> bool:
        return self._process.poll() is None

    def activate(self) -> None:  # nothing to focus without a native handle
        pass

    def close(self) -> None:
        if self._process.poll() is None:
            self._process.terminate()


class WindowsWindow(Window):
    """Wraps a ``pygetwindow`` window."""

    def __init__(self, native):
        self.native = native

    @property
    def title(self) -> Optional[str]:
        try:
            return self.native.title
        except Exception:
            return None

    @property
    def visible(self) -> bool:
        try:
            return bool(self.native.visible)
        except Exception:  # the window no longer exists
            return False

    def close(self) -> None:
        if self.visible:
            try:
                self.native.close()
            except Exception:
                log.debug("error closing window", exc_info=True)

    def activate(self) -> None:
        try:
            self.native.activate()
        except Exception:
            log.debug("could not activate window", exc_info=True)

    def resize(self, width: int, height: int) -> None:
        self.native.resizeTo(width, height)

    def move(self, x: int, y: int) -> None:
        self.native.moveTo(x, y)

    def maximize(self) -> None:
        self.native.maximize()

    def minimize(self) -> None:
        self.native.minimize()


class X11Window(ProcessWindow):
    """Linux/X11 backend based on ``xdotool`` (+ ``wmctrl`` for maximize)."""

    def __init__(self, window_id: str, process: "subprocess.Popen"):
        super().__init__(process)
        self.window_id = window_id

    @staticmethod
    def _run(*args: str) -> "subprocess.CompletedProcess":
        return subprocess.run(
            list(args), stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, universal_newlines=True
        )

    @property
    def visible(self) -> bool:
        return self._run("xdotool", "getwindowname", self.window_id).returncode == 0

    def activate(self) -> None:
        self._run("xdotool", "windowactivate", self.window_id)

    def resize(self, width: int, height: int) -> None:
        self._run("xdotool", "windowsize", self.window_id, str(width), str(height))

    def move(self, x: int, y: int) -> None:
        self._run("xdotool", "windowmove", self.window_id, str(x), str(y))

    def minimize(self) -> None:
        self._run("xdotool", "windowminimize", self.window_id)

    def maximize(self) -> None:
        if shutil.which("wmctrl"):
            self._run(
                "wmctrl", "-i", "-r", self.window_id, "-b", "add,maximized_vert,maximized_horz"
            )
        else:
            log.warning("maximize() needs 'wmctrl' on Linux")


def _find_windows_window(title: str, timeout: float) -> Optional[Window]:
    try:
        import pygetwindow
    except ImportError:
        log.warning("pygetwindow is not installed: window control is limited")
        return None
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        found = pygetwindow.getWindowsWithTitle(title)
        if found:
            return WindowsWindow(found[0])
        time.sleep(0.01)
    return None


def _find_x11_window(title: str, timeout: float, process) -> Optional[Window]:
    if not shutil.which("xdotool"):
        log.info("install 'xdotool' on Linux to enable resize/move/maximize")
        return None
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        result = subprocess.run(
            ["xdotool", "search", "--name", title],
            stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL,
            universal_newlines=True,
        )
        ids = result.stdout.split()
        if ids:
            return X11Window(ids[0], process)
        time.sleep(0.05)
    return None


def find_window(title: str, process: "subprocess.Popen", timeout: float = 10.0) -> Window:
    """Locate the browser window whose title contains ``title``.

    Always returns a usable ``Window``: when the native window cannot be found the
    limited ``ProcessWindow`` fallback is returned.
    """
    found = None
    if sys.platform == "win32":
        found = _find_windows_window(title, timeout)
    elif sys.platform.startswith("linux"):
        found = _find_x11_window(title, timeout, process)
    return found or ProcessWindow(process)
