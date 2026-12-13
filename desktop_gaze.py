"""A desktop gaze target in eye coordinates. No input hooks or focus changes."""

import ctypes as ct
import math
from ctypes import wintypes as wt


def aim(x, y, width, height):
    # Saturate smoothly far from the eye, preserving diagonal direction.
    x /= max(1, width * 0.32)
    y /= max(1, height * 0.38)
    scale = math.sqrt(1 + x * x + y * y)
    return 0.318 * x / scale, 0.115 * y / scale


class DesktopGaze:
    def __init__(self):
        self.x = self.y = 0.0
        self.user = u = ct.WinDLL("user32")
        kernel = ct.WinDLL("kernel32")
        kernel.GetConsoleWindow.restype = u.GetForegroundWindow.restype = wt.HWND
        u.GetClassNameW.argtypes = [wt.HWND, wt.LPWSTR, ct.c_int]
        u.GetClientRect.argtypes = [wt.HWND, ct.POINTER(wt.RECT)]
        u.ClientToScreen.argtypes = [wt.HWND, ct.POINTER(wt.POINT)]
        u.IsWindowVisible.argtypes = u.IsIconic.argtypes = [wt.HWND]
        # ConPTY returns an invisible console. Keep the visible terminal handle
        # from launch so changing focus doesn't move the origin of the gaze.
        console = kernel.GetConsoleWindow()
        self.window = console if console and u.IsWindowVisible(console) else None
        self.tabs = 0
        self.bind_terminal()

    def bind_terminal(self):
        hwnd = self.user.GetForegroundWindow()
        name = ct.create_unicode_buffer(128)
        self.user.GetClassNameW(hwnd, name, len(name))
        if name.value in (
            "CASCADIA_HOSTING_WINDOW_CLASS",
            "ConsoleWindowClass",
            "org.wezfurlong.wezterm",
            "Alacritty",
        ):
            self.window = hwnd
            self.tabs = 40 if name.value == "CASCADIA_HOSTING_WINDOW_CLASS" else 0

    def target(self):
        u = self.user
        pt, origin, rect = wt.POINT(), wt.POINT(), wt.RECT()
        if not u.GetCursorPos(ct.byref(pt)):
            return self.x, self.y
        hwnd = self.window
        if (
            hwnd
            and not u.IsIconic(hwnd)
            and u.GetClientRect(hwnd, ct.byref(rect))
            and u.ClientToScreen(hwnd, ct.byref(origin))
        ):
            width, height = rect.right, rect.bottom - self.tabs
            origin.y += self.tabs
        else:
            width, height = u.GetSystemMetrics(0), u.GetSystemMetrics(1)
        return aim(
            pt.x - origin.x - width / 2, pt.y - origin.y - height / 2, width, height
        )

    def update(self, dt):
        tx, ty = self.target()
        blend = -math.expm1(-dt * 17)
        self.x += (tx - self.x) * blend
        self.y += (ty - self.y) * blend
        return self.x, self.y
