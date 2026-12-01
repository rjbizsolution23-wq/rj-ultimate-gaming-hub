#!/usr/bin/env python3
"""
RJ SOVEREIGN NATIVE WINDOWS XINPUT -> BROWSER HARDWARE KEYBOARD BRIDGE (scripts/rj_xinput_to_browser_bridge.py)
Reads physical Xbox / 8BitDo Ultimate 2C controllers directly from Windows Kernel XInput1_4.dll (Slots 0..3)
at 100Hz and injects real OS-level keyboard scan codes (SendInput) ONLY when a Chrome/Edge/Antigravity window
playing RJ Sovereign Cloud Arcade is the active foreground window!

This guarantees 100% physical controller button response inside EmulatorJS on Chrome/Edge even if Chromium's
Web Gamepad API drops or isolates an 8BitDo controller!
"""

import ctypes
import time
from ctypes import wintypes

# Windows SendInput structures (full union required so sizeof(INPUT) == 40 on Win64!)
INPUT_KEYBOARD = 1
KEYEVENTF_KEYUP = 0x0002
KEYEVENTF_SCANCODE = 0x0008
ULONG_PTR = ctypes.c_uint64 if ctypes.sizeof(ctypes.c_void_p) == 8 else ctypes.c_uint32

class MOUSEINPUT(ctypes.Structure):
    _fields_ = [
        ("dx", wintypes.LONG),
        ("dy", wintypes.LONG),
        ("mouseData", wintypes.DWORD),
        ("dwFlags", wintypes.DWORD),
        ("time", wintypes.DWORD),
        ("dwExtraInfo", ULONG_PTR),
    ]

class KEYBDINPUT(ctypes.Structure):
    _fields_ = [
        ("wVk", wintypes.WORD),
        ("wScan", wintypes.WORD),
        ("dwFlags", wintypes.DWORD),
        ("time", wintypes.DWORD),
        ("dwExtraInfo", ULONG_PTR),
    ]

class HARDWAREINPUT(ctypes.Structure):
    _fields_ = [
        ("uMsg", wintypes.DWORD),
        ("wParamL", wintypes.WORD),
        ("wParamH", wintypes.WORD),
    ]

class _INPUTunion(ctypes.Union):
    _fields_ = [
        ("mi", MOUSEINPUT),
        ("ki", KEYBDINPUT),
        ("hi", HARDWAREINPUT),
    ]

class INPUT(ctypes.Structure):
    _fields_ = [("type", wintypes.DWORD), ("union", _INPUTunion)]

class XINPUT_GAMEPAD(ctypes.Structure):
    _fields_ = [
        ("wButtons", ctypes.c_ushort),
        ("bLT", ctypes.c_ubyte),
        ("bRT", ctypes.c_ubyte),
        ("sLX", ctypes.c_short),
        ("sLY", ctypes.c_short),
        ("sRX", ctypes.c_short),
        ("sRY", ctypes.c_short),
    ]

class XINPUT_STATE(ctypes.Structure):
    _fields_ = [("dwPacketNumber", ctypes.c_ulong), ("Gamepad", XINPUT_GAMEPAD)]

user32 = ctypes.windll.user32
xinput = ctypes.windll.xinput1_4
try:
    XInputGetStateEx = xinput[100]
    XInputGetStateEx.argtypes = [ctypes.c_uint, ctypes.POINTER(XINPUT_STATE)]
    XInputGetStateEx.restype = ctypes.c_uint
except Exception:
    XInputGetStateEx = xinput.XInputGetState

# EmulatorJS Default Keyboard Virtual Key Codes (exact match to src/emulator.js default keyMap!)
# Up=38, Down=40, Left=37, Right=39, Enter=13 (Start), Shift=16 (Select), Z=90 (B), X=88 (A), A=65 (Y), S=83 (X), Q=81 (L), E=69 (R)
VK_MAP = {
    "UP":     (0x26, 0x48),  # ArrowUp
    "DOWN":   (0x28, 0x50),  # ArrowDown
    "LEFT":   (0x25, 0x4B),  # ArrowLeft
    "RIGHT":  (0x27, 0x4D),  # ArrowRight
    "START":  (0x0D, 0x1C),  # Enter
    "SELECT": (0x10, 0x2A),  # Left Shift
    "B":      (0x5A, 0x2C),  # Z (Bottom face / Xbox A)
    "A":      (0x58, 0x2D),  # X (Right face / Xbox B)
    "Y":      (0x41, 0x1E),  # A (Left face / Xbox X)
    "X":      (0x53, 0x1F),  # S (Top face / Xbox Y)
    "L1":     (0x51, 0x10),  # Q
    "R1":     (0x45, 0x12),  # E
}

def send_key(vk: int, scan: int, pressed: bool) -> None:
    flags = 0 if pressed else KEYEVENTF_KEYUP
    if vk in (0x25, 0x26, 0x27, 0x28):
        flags |= 0x0001  # KEYEVENTF_EXTENDEDKEY for arrow keys
    inp = INPUT(type=INPUT_KEYBOARD)
    inp.union.ki = KEYBDINPUT(wVk=vk, wScan=scan, dwFlags=flags, time=0, dwExtraInfo=0)
    user32.SendInput(1, ctypes.byref(inp), ctypes.sizeof(INPUT))

def is_arcade_foreground() -> bool:
    hwnd = user32.GetForegroundWindow()
    if not hwnd:
        return False
    buf = ctypes.create_unicode_buffer(256)
    user32.GetWindowTextW(hwnd, buf, 256)
    title = buf.value.lower()
    return ("rj sovereign" in title) or ("rj arcade" in title) or ("cloud arcade" in title) or ("rj-sovereign-arcade" in title)

def main() -> None:
    prev_state = {k: False for k in VK_MAP}
    while True:
        try:
            active_arcade = is_arcade_foreground()
            cur_state = {k: False for k in VK_MAP}

            if active_arcade:
                for slot in range(4):
                    st = XINPUT_STATE()
                    if XInputGetStateEx(slot, ctypes.byref(st)) == 0:
                        gp = st.Gamepad
                        wb = gp.wButtons
                        cur_state["UP"]     = cur_state["UP"]     or bool(wb & 0x0001) or (gp.sLY >  12000)
                        cur_state["DOWN"]   = cur_state["DOWN"]   or bool(wb & 0x0002) or (gp.sLY < -12000)
                        cur_state["LEFT"]   = cur_state["LEFT"]   or bool(wb & 0x0004) or (gp.sLX < -12000)
                        cur_state["RIGHT"]  = cur_state["RIGHT"]  or bool(wb & 0x0008) or (gp.sLX >  12000)
                        cur_state["START"]  = cur_state["START"]  or bool(wb & 0x0010)
                        cur_state["SELECT"] = cur_state["SELECT"] or bool(wb & 0x0020)
                        cur_state["L1"]     = cur_state["L1"]     or bool(wb & 0x0100) or (gp.bLT > 60)
                        cur_state["R1"]     = cur_state["R1"]     or bool(wb & 0x0200) or (gp.bRT > 60)
                        cur_state["B"]      = cur_state["B"]      or bool(wb & 0x1000)  # Xbox A
                        cur_state["A"]      = cur_state["A"]      or bool(wb & 0x2000)  # Xbox B
                        cur_state["Y"]      = cur_state["Y"]      or bool(wb & 0x4000)  # Xbox X
                        cur_state["X"]      = cur_state["X"]      or bool(wb & 0x8000)  # Xbox Y

            for name, is_down in cur_state.items():
                if is_down != prev_state[name]:
                    prev_state[name] = is_down
                    vk, scan = VK_MAP[name]
                    send_key(vk, scan, is_down)
        except Exception:
            pass
        time.sleep(0.01)  # 100Hz polling

if __name__ == "__main__":
    main()
