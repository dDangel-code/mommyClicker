"""Снимок поля через GDI, только в памяти."""

from __future__ import annotations

import ctypes as ct
import struct
from ctypes import wintypes as wt

from mommyclicker.core.frame import Frame
from mommyclicker.core.spacing import SIDE


def capture_field(bounds) -> Frame | None:
    left, top, right, bottom = bounds
    margin = SIDE // 2
    user = ct.windll.user32
    # Ограничиваем снимок виртуальным экраном, включая мониторы левее основного.
    sx, sy, sw, sh = (user.GetSystemMetrics(k) for k in (76, 77, 78, 79))
    x, y = max(sx, left - margin), max(sy, top - margin)
    width = min(sx + sw, right + margin + 1) - x
    height = min(sy + sh, bottom + margin + 1) - y
    if width <= 0 or height <= 0:
        return None
    gdi = ct.windll.gdi32
    user.GetDC.restype = wt.HDC
    user.ReleaseDC.argtypes = [wt.HWND, wt.HDC]
    gdi.CreateCompatibleDC.argtypes = [wt.HDC]
    gdi.CreateCompatibleDC.restype = wt.HDC
    gdi.CreateDIBSection.argtypes = [
        wt.HDC,
        ct.c_void_p,
        wt.UINT,
        ct.POINTER(ct.c_void_p),
        wt.HANDLE,
        wt.DWORD,
    ]
    gdi.CreateDIBSection.restype = wt.HBITMAP
    gdi.SelectObject.argtypes = [wt.HDC, wt.HANDLE]
    gdi.SelectObject.restype = wt.HANDLE
    gdi.BitBlt.argtypes = [
        wt.HDC,
        ct.c_int,
        ct.c_int,
        ct.c_int,
        ct.c_int,
        wt.HDC,
        ct.c_int,
        ct.c_int,
        wt.DWORD,
    ]
    gdi.DeleteObject.argtypes = [wt.HANDLE]
    gdi.DeleteDC.argtypes = [wt.HDC]

    # Отрицательная высота DIB сохраняет порядок строк сверху вниз.
    header = ct.create_string_buffer(struct.pack("<IiiHH24x", 40, width, -height, 1, 32))
    bits = ct.c_void_p()
    screen = user.GetDC(None)
    if not screen:
        return None
    dc = bitmap = old = None
    try:
        dc = gdi.CreateCompatibleDC(screen)
        if not dc:
            return None
        bitmap = gdi.CreateDIBSection(screen, header, 0, ct.byref(bits), None, 0)
        if not bitmap or not bits.value:
            return None
        old = gdi.SelectObject(dc, bitmap)
        if not old or not gdi.BitBlt(dc, 0, 0, width, height, screen, x, y, 0x00CC0020):
            return None
        gdi.GdiFlush()
        data = ct.string_at(bits, width * height * 4)
        rgb = bytearray(width * height * 3)
        rgb[::3], rgb[1::3], rgb[2::3] = data[2::4], data[1::4], data[::4]
        return Frame(width, height, bytes(rgb), width * 3, x, y)
    finally:
        if old:
            gdi.SelectObject(dc, old)
        if bitmap:
            gdi.DeleteObject(bitmap)
        if dc:
            gdi.DeleteDC(dc)
        user.ReleaseDC(None, screen)
