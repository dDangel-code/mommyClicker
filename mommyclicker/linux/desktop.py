"""Разрешение на один монитор и левый клик через GNOME."""

from __future__ import annotations

import time

from gi.repository import Gio

from mommyclicker.core.mouse import MOVE_TO_PRESS, PRESS_TO_RELEASE
from mommyclicker.linux.capture import snapshot
from mommyclicker.linux.portal import BUS, CAST, PATH, PREFIX, REMOTE, Portal, V


class Desktop:
    def __init__(self, on_closed):
        self.relative_size = None
        self.strip = None
        self.on_closed = on_closed
        self.watcher = None
        self.portal = Portal()
        self.session = None
        self.frame = None

    def open(self):
        self.session = self.portal.create(REMOTE)
        self.watcher = self.portal.bus.signal_subscribe(
            BUS,
            PREFIX + "Session",
            "Closed",
            self.session,
            None,
            Gio.DBusSignalFlags.NONE,
            self.revoked,
        )
        self.portal.request(REMOTE, "SelectDevices", "o", self.session, types=V("u", 2))
        self.portal.request(
            CAST, "SelectSources", "o", self.session, types=V("u", 1), multiple=V("b", False)
        )
        result = self.portal.request(REMOTE, "Start", "os", self.session, "")
        if not result.get("devices", 0) & 2 or len(result.get("streams", [])) != 1:
            raise RuntimeError("Выберите один экран и включите управление мышью в окне GNOME.")
        self.node, properties = result["streams"][0]
        self.serial = properties.get("pipewire-serial")
        self.relative_size = None
        self.size = properties.get("logical_size") or properties.get("size")
        if not self.size or min(self.size) <= 0:
            raise RuntimeError("Не удалось определить размер монитора.")

    def capture(self):
        try:
            if not self.session:
                self.open()
            reply, files = self.portal.bus.call_with_unix_fd_list_sync(
                BUS,
                PATH,
                CAST,
                "OpenPipeWireRemote",
                V("(oa{sv})", (self.session, {})),
                None,
                Gio.DBusCallFlags.NONE,
                5000,
                None,
                None,
            )
            self.frame = snapshot(files.get(reply.unpack()[0]), self.node, self.serial)
            return self.frame
        except Exception:
            self.close()
            raise

    def revoked(self, bus, sender, path, interface, name, params):
        if self.session == path:
            self.session = None
            self.close()
            self.on_closed()

    def close(self):
        if self.watcher:
            self.portal.bus.signal_unsubscribe(self.watcher)
            self.watcher = None
        self.portal.close(self.session)
        self.session = None
        self.frame = None

    def in_stop_corner(self):
        return False

    def move(self, x, y, *, probe=False):
        ax, ay = self.frame.logical(x, y, self.size)
        if self.relative_size:
            # При проверке оставляем ход для измерения масштаба даже в центре экрана.
            offset = 64 if probe else 0
            ax = min(max(x - offset, 0), self.size[0] - 1)
            ay = min(max(y - offset, 0), self.size[1] - 1)
        self.portal.call(
            REMOTE,
            "NotifyPointerMotionAbsolute",
            V("(oa{sv}udd)", (self.session, {}, self.node, ax, ay)),
        )
        if self.relative_size and (ax, ay) != (x, y):
            dx = (x - ax) * self.relative_size[0] / self.frame.width
            dy = (y - ay) * self.relative_size[1] / self.frame.height
            self.portal.call(
                REMOTE, "NotifyPointerMotion", V("(oa{sv}dd)", (self.session, {}, dx, dy))
            )

    def click(self, x, y, times):
        if self.strip:
            self.strip.before_click((x, y))
        self.move(x, y)
        time.sleep(MOVE_TO_PRESS)
        for _ in range(times):
            try:
                self.button(1)
                time.sleep(PRESS_TO_RELEASE)
            finally:
                self.button(0)

    def button(self, state):
        self.portal.call(
            REMOTE, "NotifyPointerButton", V("(oa{sv}iu)", (self.session, {}, 272, state))
        )
