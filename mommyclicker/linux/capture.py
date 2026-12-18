"""Один кадр из разрешённого потока PipeWire или из локального файла."""

from __future__ import annotations

import os

import gi

from mommyclicker.linux.frame import Frame

gi.require_version("GdkPixbuf", "2.0")
from gi.repository import GdkPixbuf, GLib  # noqa: E402


def load_image(path):
    image = GdkPixbuf.Pixbuf.new_from_file(str(path))
    if image.get_has_alpha():
        image = image.composite_color_simple(
            image.get_width(), image.get_height(), GdkPixbuf.InterpType.NEAREST, 255, 8, 0, 0
        )
    return Frame(image.get_width(), image.get_height(), image.get_pixels(), image.get_rowstride())


def preview(frame, width, height):
    image = GdkPixbuf.Pixbuf.new_from_bytes(
        GLib.Bytes.new(frame.rgb),
        GdkPixbuf.Colorspace.RGB,
        False,
        8,
        frame.width,
        frame.height,
        frame.stride,
    )
    small = image.scale_simple(width, height, GdkPixbuf.InterpType.BILINEAR)
    return small.save_to_bufferv("png", [], [])[1]


def snapshot(fd, node, serial):
    try:
        return _read_frame(fd, node, serial)
    finally:
        os.close(fd)


def _read_frame(fd, node, serial):
    gi.require_version("Gst", "1.0")
    gi.require_version("GstApp", "1.0")
    from gi.repository import Gst, GstApp  # noqa: F401

    Gst.init(None)
    target = f"target-object={int(serial)}" if serial else f"path={int(node)}"
    pipeline = Gst.parse_launch(
        f"pipewiresrc fd={fd} {target} ! videoconvert ! video/x-raw,format=RGB "
        "! appsink name=frame sync=false max-buffers=1 drop=true"
    )
    try:
        pipeline.set_state(Gst.State.PLAYING)
        sample = pipeline.get_by_name("frame").try_pull_sample(5 * Gst.SECOND)
        if not sample:
            raise RuntimeError("Нет кадра PipeWire. Проверьте доступ к монитору.")
        caps = sample.get_caps().get_structure(0)
        width, height = (caps.get_value(key) for key in ("width", "height"))
        buf = sample.get_buffer()
        stride = (width * 3 + 3) & ~3
        if buf.get_size() != height * stride:
            raise RuntimeError("Неизвестный формат кадра PipeWire")
        return Frame(width, height, buf.extract_dup(0, buf.get_size()), stride)
    finally:
        pipeline.set_state(Gst.State.NULL)
