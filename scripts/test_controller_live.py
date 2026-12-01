#!/usr/bin/env python3
"""Live Windows Gamepad Diagnostic & Test Utility (scripts/test_controller_live.py)"""
import ctypes
import time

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

class JOYCAPSW(ctypes.Structure):
    _fields_ = [
        ("wMid", ctypes.c_ushort), ("wPid", ctypes.c_ushort),
        ("szPname", ctypes.c_wchar * 32),
        ("wXmin", ctypes.c_uint), ("wXmax", ctypes.c_uint),
        ("wYmin", ctypes.c_uint), ("wYmax", ctypes.c_uint),
        ("wZmin", ctypes.c_uint), ("wZmax", ctypes.c_uint),
        ("wNumButtons", ctypes.c_uint),
        ("wPeriodMin", ctypes.c_uint), ("wPeriodMax", ctypes.c_uint),
        ("wRmin", ctypes.c_uint), ("wRmax", ctypes.c_uint),
        ("wUmin", ctypes.c_uint), ("wUmax", ctypes.c_uint),
        ("wVmin", ctypes.c_uint), ("wVmax", ctypes.c_uint),
        ("wCaps", ctypes.c_uint), ("wMaxAxes", ctypes.c_uint), ("wNumAxes", ctypes.c_uint),
        ("wMaxButtons", ctypes.c_uint),
        ("szRegKey", ctypes.c_wchar * 32), ("szOEMVxD", ctypes.c_wchar * 260),
    ]

class JOYINFOEX(ctypes.Structure):
    _fields_ = [
        ("dwSize", ctypes.c_ulong), ("dwFlags", ctypes.c_ulong),
        ("dwXpos", ctypes.c_ulong), ("dwYpos", ctypes.c_ulong),
        ("dwZpos", ctypes.c_ulong), ("dwRpos", ctypes.c_ulong),
        ("dwUpos", ctypes.c_ulong), ("dwVpos", ctypes.c_ulong),
        ("dwButtons", ctypes.c_ulong), ("dwButtonNumber", ctypes.c_ulong),
        ("dwPOV", ctypes.c_ulong), ("dwReserved1", ctypes.c_ulong), ("dwReserved2", ctypes.c_ulong),
    ]

def main():
    xinput = ctypes.windll.xinput1_4
    fn = xinput[100]
    fn.argtypes = [ctypes.c_uint, ctypes.POINTER(XINPUT_STATE)]
    fn.restype = ctypes.c_uint

    print("=== XINPUT SLOTS 0-3 ===")
    for s in range(4):
        st = XINPUT_STATE()
        res = fn(s, ctypes.byref(st))
        print(f"Slot {s}: res={res} (0=OK), pkt={st.dwPacketNumber}, wBtn=0x{st.Gamepad.wButtons:04x}, LT={st.Gamepad.bLT}, RT={st.Gamepad.bRT}, LX={st.Gamepad.sLX}, LY={st.Gamepad.sLY}")

    print("\n=== WINMM JOYSTICKS 0-15 ===")
    winmm = ctypes.windll.winmm
    for j in range(16):
        ji = JOYINFOEX()
        ji.dwSize = ctypes.sizeof(JOYINFOEX)
        ji.dwFlags = 0xFF
        if winmm.joyGetPosEx(j, ctypes.byref(ji)) == 0:
            caps = JOYCAPSW()
            winmm.joyGetDevCapsW(j, ctypes.byref(caps), ctypes.sizeof(JOYCAPSW))
            print(f"WinMM Slot {j}: VID=0x{caps.wMid:04x} PID=0x{caps.wPid:04x} Name='{caps.szPname}' NumBtns={caps.wNumButtons} NumAxes={caps.wNumAxes} dwButtons=0x{ji.dwButtons:08x} X={ji.dwXpos} Y={ji.dwYpos} POV={ji.dwPOV}")

if __name__ == "__main__":
    main()
