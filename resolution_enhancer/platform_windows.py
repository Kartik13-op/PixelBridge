import ctypes
import sys

WDA_EXCLUDEFROMCAPTURE = 0x11


def make_dpi_aware():
    if sys.platform != "win32":
        return

    try:
        ctypes.windll.shcore.SetProcessDpiAwareness(2)
    except Exception:
        try:
            ctypes.windll.user32.SetProcessDPIAware()
        except Exception:
            pass


def configure_windows_overlay(hwnd, target_rect, click_through, exclude_from_capture):
    if sys.platform != "win32":
        return True

    import win32con
    import win32gui

    exstyle = win32gui.GetWindowLong(hwnd, win32con.GWL_EXSTYLE)
    exstyle |= win32con.WS_EX_TOPMOST | win32con.WS_EX_NOACTIVATE
    if click_through:
        exstyle |= win32con.WS_EX_TRANSPARENT | win32con.WS_EX_LAYERED
    win32gui.SetWindowLong(hwnd, win32con.GWL_EXSTYLE, exstyle)
    if click_through:
        win32gui.SetLayeredWindowAttributes(hwnd, 0, 255, win32con.LWA_ALPHA)
    win32gui.SetWindowPos(
        hwnd,
        win32con.HWND_TOPMOST,
        target_rect.left,
        target_rect.top,
        target_rect.width,
        target_rect.height,
        win32con.SWP_SHOWWINDOW | win32con.SWP_NOACTIVATE,
    )

    if not exclude_from_capture:
        return True

    result = ctypes.windll.user32.SetWindowDisplayAffinity(hwnd, WDA_EXCLUDEFROMCAPTURE)
    if result:
        return True

    print("Windows did not allow overlay capture exclusion. Use a second monitor if the image turns black.")
    return False

