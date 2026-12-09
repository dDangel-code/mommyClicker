"""Глобальные клавиши F8, F9 и Esc: работают, даже когда в фокусе игра."""

from pynput import keyboard

KEYS = {
    keyboard.Key.f8: "f8",
    keyboard.Key.f9: "f9",
    keyboard.Key.esc: "esc",
}


def listen(on_key) -> keyboard.Listener:
    """Запускает слушатель. on_key("f8" | "f9" | "esc") вызывается из чужого потока."""

    def on_press(key):
        name = KEYS.get(key)
        if name:
            on_key(name)

    listener = keyboard.Listener(on_press=on_press)
    listener.daemon = True
    listener.start()
    return listener
