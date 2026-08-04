from __future__ import annotations

import ctypes
import logging
import os
import subprocess
from datetime import datetime
from pathlib import Path
from typing import Callable, Optional

pyautogui = None

from assistant.config import SCREENSHOT_DIR


logger = logging.getLogger(__name__)
ConfirmCallback = Callable[[str], bool]


class WindowsController:
    def __init__(self, confirm: Optional[ConfirmCallback] = None) -> None:
        self.confirm = confirm or (lambda message: False)

    def lock(self) -> str:
        ctypes.windll.user32.LockWorkStation()
        return "Locking your PC."

    def shutdown(self) -> str:
        if not self.confirm("Shutdown the PC now?"):
            return "Shutdown cancelled."
        subprocess.Popen(["shutdown", "/s", "/t", "5"])
        return "Shutting down in five seconds."

    def restart(self) -> str:
        if not self.confirm("Restart the PC now?"):
            return "Restart cancelled."
        subprocess.Popen(["shutdown", "/r", "/t", "5"])
        return "Restarting in five seconds."

    def sleep(self) -> str:
        if not self.confirm("Put the PC to sleep now?"):
            return "Sleep cancelled."
        subprocess.Popen(["rundll32.exe", "powrprof.dll,SetSuspendState", "0,1,0"])
        return "Putting the PC to sleep."

    def volume_up(self) -> str:
        try:
            global pyautogui
            if pyautogui is None:
                import pyautogui as _pyautogui

                pyautogui = _pyautogui
            pyautogui.press("volumeup", presses=5)
        except Exception:
            return "Cannot adjust volume: pyautogui not available."
        return "Volume increased."

    def volume_down(self) -> str:
        try:
            global pyautogui
            if pyautogui is None:
                import pyautogui as _pyautogui

                pyautogui = _pyautogui
            pyautogui.press("volumedown", presses=5)
        except Exception:
            return "Cannot adjust volume: pyautogui not available."
        return "Volume decreased."

    def mute(self) -> str:
        try:
            global pyautogui
            if pyautogui is None:
                import pyautogui as _pyautogui

                pyautogui = _pyautogui
            pyautogui.press("volumemute")
        except Exception:
            return "Cannot mute volume: pyautogui not available."
        return "Volume muted."

    def screenshot(self) -> str:
        SCREENSHOT_DIR.mkdir(parents=True, exist_ok=True)
        path = SCREENSHOT_DIR / f"screenshot-{datetime.now().strftime('%Y%m%d-%H%M%S')}.png"
        try:
            global pyautogui
            if pyautogui is None:
                import pyautogui as _pyautogui

                pyautogui = _pyautogui
            pyautogui.screenshot(str(path))
        except Exception:
            return "Cannot take screenshot: pyautogui not available."
        return f"Screenshot saved to {path}."

    def empty_recycle_bin(self) -> str:
        if not self.confirm("Empty the recycle bin? This cannot be undone."):
            return "Recycle bin cleanup cancelled."
        try:
            import winshell

            winshell.recycle_bin().empty(confirm=False, show_progress=False, sound=False)
            return "Recycle bin emptied."
        except Exception as exc:
            logger.exception("Empty recycle bin failed")
            return f"I could not empty the recycle bin: {exc}"

    def set_brightness(self, percent: int) -> str:
        percent = max(0, min(100, percent))
        try:
            import screen_brightness_control as sbc

            sbc.set_brightness(percent)
            return f"Brightness set to {percent} percent."
        except Exception as exc:
            logger.exception("Brightness control failed")
            return f"Brightness control is not available on this device: {exc}"

    def wifi(self, enabled: bool) -> str:
        state = "enabled" if enabled else "disabled"
        command = "Enable-NetAdapter" if enabled else "Disable-NetAdapter"
        subprocess.Popen(
            ["powershell", "-NoProfile", "-Command", f"Get-NetAdapter -Name 'Wi-Fi' | {command} -Confirm:$false"],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        return f"WiFi {state}. Administrator permission may be required."

    def open_settings(self, page: str = "") -> str:
        target = f"ms-settings:{page}" if page else "ms-settings:"
        os.startfile(target)
        return "Opening Windows settings."

