"""Запросы к системному порталу с подтверждением пользователя."""

from __future__ import annotations

from uuid import uuid4

from gi.repository import Gio, GLib

BUS = "org.freedesktop.portal.Desktop"
PATH = "/org/freedesktop/portal/desktop"
PREFIX = "org.freedesktop.portal."
REMOTE = PREFIX + "RemoteDesktop"
CAST = PREFIX + "ScreenCast"
SHORTCUTS = PREFIX + "GlobalShortcuts"
V = GLib.Variant


class Portal:
    def __init__(self):
        self.bus = Gio.bus_get_sync(Gio.BusType.SESSION, None)

    def call(self, interface, method, args, path=PATH):
        return self.bus.call_sync(
            BUS, path, interface, method, args, None, Gio.DBusCallFlags.NONE, 5000, None
        ).unpack()

    def request(self, interface, method, signature="", *args, **options):
        token = "mc" + uuid4().hex
        sender = self.bus.get_unique_name()[1:].replace(".", "_")
        path = f"{PATH}/request/{sender}/{token}"
        loop = GLib.MainLoop()
        replies = []

        def response(bus, sender, path, iface, name, params):
            replies.append(params.unpack())
            loop.quit()

        subscription = self.bus.signal_subscribe(
            BUS, PREFIX + "Request", "Response", path, None, Gio.DBusSignalFlags.NONE, response
        )
        try:
            options["handle_token"] = V("s", token)
            params = V("(" + signature + "a{sv})", (*args, options))
            (handle,) = self.call(interface, method, params)
            if handle != path:
                raise RuntimeError("Портал вернул неизвестный адрес запроса.")
            timeout = GLib.timeout_add_seconds(120, loop.quit)
            try:
                if not replies:
                    loop.run()
            finally:
                if replies:
                    GLib.source_remove(timeout)
            if not replies:
                self.call(PREFIX + "Request", "Close", None, path)
                raise RuntimeError("Время ожидания разрешения истекло.")
        finally:
            self.bus.signal_unsubscribe(subscription)
        code, result = replies[0]
        if code:
            raise RuntimeError("Доступ не предоставлен или выбор отменён.")
        return result

    def create(self, interface):
        result = self.request(
            interface, "CreateSession", session_handle_token=V("s", "mc" + uuid4().hex)
        )
        return result["session_handle"]

    def close(self, session):
        if session:
            try:
                self.call(PREFIX + "Session", "Close", None, session)
            except GLib.Error:
                pass


def poll(root):
    context = GLib.MainContext.default()
    for _ in range(10):
        if not context.iteration(False):
            break
    root.after(40, poll, root)
