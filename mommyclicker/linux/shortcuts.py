"""Глобальные клавиши только с разрешения пользователя."""

from gi.repository import Gio

from mommyclicker.linux.portal import BUS, PATH, SHORTCUTS, V


class Shortcuts:
    def __init__(self, portal, action):
        self.portal = portal
        self.action = action
        self.session = None
        self.subscription = None

    def enable(self):
        self.session = self.portal.create(SHORTCUTS)
        entries = [
            (key, {"description": V("s", label), "preferred_trigger": V("s", trigger)})
            for key, label, trigger in (
                ("f8", "Начать или приостановить сбор", "F8"),
                ("f9", "Выбрать грядку", "F9"),
                ("esc", "Остановить сбор", "CTRL+ALT+Escape"),
            )
        ]
        result = self.portal.request(
            SHORTCUTS, "BindShortcuts", "oa(sa{sv})s", self.session, entries, ""
        )
        self.subscription = self.portal.bus.signal_subscribe(
            BUS, SHORTCUTS, "Activated", PATH, None, Gio.DBusSignalFlags.NONE, self.activated
        )
        return {
            key for key, props in result.get("shortcuts", []) if props.get("trigger_description")
        }

    def activated(self, bus, sender, path, interface, name, params):
        session, key, *_ = params.unpack()
        if session == self.session:
            self.action(key)

    def close(self):
        if self.subscription:
            self.portal.bus.signal_unsubscribe(self.subscription)
        self.portal.close(self.session)
