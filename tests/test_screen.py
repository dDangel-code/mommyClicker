"""Захват и освобождение ресурсов GDI без реального экрана."""

import ctypes
from unittest.mock import Mock, call

import pytest

from mommyclicker.core.screen import capture_field
from mommyclicker.core.spacing import SIDE


@pytest.mark.parametrize("copied", [True, False])
def test_capture_releases_handles_even_on_failure(monkeypatch, copied):
    library = Mock()
    monkeypatch.setattr(ctypes, "windll", library, raising=False)
    user, gdi = library.user32, library.gdi32
    user.GetSystemMetrics.side_effect = [-1920, -1080, 3840, 2160]
    user.GetDC.return_value = 10
    gdi.CreateCompatibleDC.return_value = 11
    gdi.SelectObject.return_value = 12
    gdi.BitBlt.return_value = copied
    data = ctypes.create_string_buffer(bytes([10, 20, 70, 0]) * (SIDE + 1) ** 2)

    def allocate(screen, header, usage, bits, section, offset):
        ctypes.cast(bits, ctypes.POINTER(ctypes.c_void_p))[0] = ctypes.addressof(data)
        return 13

    gdi.CreateDIBSection.side_effect = allocate
    frame = capture_field((-200, 50, -200, 50))
    if copied:
        assert frame.rgb[:3] == bytes([70, 20, 10])
        assert frame.patch((-200, 50), (-200, 50)) == bytes([30]) * SIDE**2
    else:
        assert frame is None
    gdi.BitBlt.assert_called_once_with(11, 0, 0, SIDE + 1, SIDE + 1, 10, -312, -62, 0x00CC0020)
    assert gdi.SelectObject.call_args_list == [call(11, 13), call(11, 12)]
    gdi.DeleteObject.assert_called_once_with(13)
    gdi.DeleteDC.assert_called_once_with(11)
    user.ReleaseDC.assert_called_once_with(None, 10)
