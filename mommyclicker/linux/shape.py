"""Обрезаем зелёное окно по контуру выделения в XWayland."""

import ctypes as c


class Shape:
    def __init__(self, window):
        self.x = c.CDLL("libX11.so.6")
        self.ext = c.CDLL("libXext.so.6")
        self.x.XOpenDisplay.restype = self.x.XPolygonRegion.restype = c.c_void_p
        self.display = c.c_void_p(self.x.XOpenDisplay(None))
        if not self.display:
            raise RuntimeError("Не удалось открыть экран XWayland")
        self.window = c.c_ulong()
        children = c.c_void_p()
        self.x.XQueryTree(
            self.display,
            c.c_ulong(window.winfo_id()),
            c.byref(c.c_ulong()),
            c.byref(self.window),
            c.byref(children),
            c.byref(c.c_uint()),
        )
        if children:
            self.x.XFree(children)

    def update(self, coords):
        points = (c.c_short * len(coords))(*coords)
        region = c.c_void_p(self.x.XPolygonRegion(points, len(coords) // 2, 0))
        self.ext.XShapeCombineRegion(self.display, self.window, 0, 0, 0, region, 0)
        self.x.XDestroyRegion(region)
        self.x.XFlush(self.display)

    def close(self):
        self.x.XCloseDisplay(self.display)
