"""Преобразование координат кадра GNOME."""

from mommyclicker.core.frame import Frame as RGBFrame


class Frame(RGBFrame):
    def map_point(self, x, y, width, height):
        return x * self.width // width, y * self.height // height

    def logical(self, x, y, size):
        if not (0 <= x < self.width and 0 <= y < self.height):
            raise ValueError("Точка за пределами выбранного экрана")
        return x * size[0] / self.width, y * size[1] / self.height
