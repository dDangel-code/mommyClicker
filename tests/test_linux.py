"""Linux без запроса доступа к экрану и без ввода в игру."""

import sys
from unittest.mock import Mock

import pytest

pytestmark = pytest.mark.skipif(sys.platform != "linux", reason="Linux")


def test_capture_uses_image_coordinates_and_row_stride():
    from mommyclicker.core.spacing import SIDE
    from mommyclicker.linux.frame import Frame

    row = bytes([20, 40, 100]) * 300 + bytes(4)
    frame = Frame(300, 240, row * 240, 904)
    assert frame.patch((80, 90), (220, 150)) == bytes([50]) * SIDE**2
    assert frame.patch((0, 0), (5, 6)) is None
    assert frame.map_point(75, 60, 150, 120) == (150, 120)


def test_logical_position_and_bounds():
    from mommyclicker.linux.frame import Frame

    frame = Frame(1920, 1080, b"", 5760)
    assert frame.logical(960, 540, (1280, 720)) == (640, 360)
    with pytest.raises(ValueError):
        frame.logical(-1, 200, (1280, 720))


def test_engine_uses_selected_pointer():
    from mommyclicker.core.engine import Engine

    pointer = Mock()
    pointer.in_stop_corner.return_value = False
    engine = Engine(pointer)
    engine._resume.set()
    engine._click_all([(20, 30)], 0, 1)
    pointer.click.assert_called_once_with(20, 30, 1)


def test_portal_requests_pointer_only_and_releases_button(monkeypatch):
    pytest.importorskip("gi")
    from mommyclicker.linux import desktop

    portal = Mock()
    monkeypatch.setattr(desktop, "Portal", lambda: portal)
    portal.create.return_value = "/session"
    portal.request.side_effect = [{}, {}, {"devices": 2, "streams": [(52, {"size": (1280, 720)})]}]
    device = desktop.Desktop(Mock())
    device.open()
    assert portal.request.call_args_list[0].kwargs["types"].unpack() == 2
    device.frame = Mock()
    device.frame.logical.return_value = 10.0, 20.0
    device.click(15, 30, 1)
    events = [entry.args[2].unpack() for entry in portal.call.call_args_list]
    assert events == [
        ("/session", {}, 52, 10.0, 20.0),
        ("/session", {}, 272, 1),
        ("/session", {}, 272, 0),
    ]
    device.revoked(None, None, "/session", None, None, None)
    assert device.frame is None
    device.on_closed.assert_called_once()


def test_denied_permission_closes_session(monkeypatch):
    pytest.importorskip("gi")
    from mommyclicker.linux import desktop

    portal = Mock()
    monkeypatch.setattr(desktop, "Portal", lambda: portal)
    portal.create.return_value = "/session"
    portal.request.side_effect = [{}, {}, {"devices": 0, "streams": []}]
    device = desktop.Desktop(Mock())
    with pytest.raises(RuntimeError):
        device.capture()
    portal.close.assert_called_once_with("/session")
    assert device.session is None
    portal.bus.call_with_unix_fd_list_sync.assert_not_called()


def test_portal_response_uses_private_request_token(monkeypatch):
    pytest.importorskip("gi")
    from mommyclicker.linux import portal

    bus = Mock()
    monkeypatch.setattr(portal.Gio, "bus_get_sync", lambda *args: bus)
    bus.get_unique_name.return_value = ":1.19"

    def reply(*args):
        token = args[4].unpack()[0]["handle_token"]
        path = f"{portal.PATH}/request/1_19/{token}"
        sub = bus.signal_subscribe.call_args.args
        assert sub[3] == path
        data = portal.V("(ua{sv})", (0, {"session_handle": portal.V("s", "/session")}))
        portal.GLib.idle_add(sub[6], bus, None, path, None, None, data)
        return portal.V("(o)", (path,))

    bus.call_sync.side_effect = reply
    assert portal.Portal().create(portal.REMOTE) == "/session"
    bus.signal_unsubscribe.assert_called_once()


def test_gstreamer_converts_one_rgb_sample(monkeypatch):
    gi = pytest.importorskip("gi")
    gi.require_version("Gst", "1.0")
    from gi.repository import Gst

    from mommyclicker.linux.capture import _read_frame

    Gst.init(None)
    parse = Gst.parse_launch

    def fake_camera(description):
        tail = description.split("!", 1)[1]
        return parse("videotestsrc num-buffers=1 ! video/x-raw,width=320,height=240 !" + tail)

    monkeypatch.setattr(Gst, "parse_launch", fake_camera)
    frame = _read_frame(1, 2, None)
    assert (frame.width, frame.height, len(frame.rgb)) == (320, 240, 320 * 240 * 3)


@pytest.mark.parametrize(
    "dpi,height,expected", [(192.19, 1728, 2), (192, 1080, 1.25), (96, 768, 1)]
)
def test_interface_scale_respects_dpi_and_available_height(dpi, height, expected):
    from mommyclicker.linux.windows import screen_scale

    root = Mock()
    root.winfo_fpixels.return_value = dpi
    root.winfo_screenheight.return_value = height
    assert screen_scale(root) == expected


def live_selection(monkeypatch, positions):
    from mommyclicker.linux import selection
    from mommyclicker.linux.frame import Frame

    owner = Mock()
    owner.drawing = False
    owner.root.winfo_screenwidth.return_value = 3072
    owner.root.winfo_screenheight.return_value = 1728
    owner.root.winfo_rootx.return_value = 0
    owner.root.winfo_rooty.return_value = 0
    owner.root.winfo_width.return_value = 680
    owner.root.winfo_height.return_value = 168
    owner.desktop.frame = Frame(1920, 1080, b"", 5760)
    owner.desktop.relative_size = None
    owner.desktop.size = (1536, 864)
    layer = Mock()
    layer.winfo_pointerxy.side_effect = positions
    layer.after.side_effect = lambda delay, action: action()
    monkeypatch.setattr(selection.tk, "Toplevel", Mock(return_value=layer))
    return selection.LiveSelection(owner)


def test_linux_corrects_fractional_scale_before_clicking(monkeypatch):
    from unittest.mock import call

    selection = live_selection(monkeypatch, [(660, 845), (826, 1056), (2871, 1101)])
    selection.mark(Mock(x_root=826, y_root=1056))
    assert selection.desktop.size == (1536, 864)
    assert selection.desktop.relative_size == (1536, 864)
    assert selection.first == (516, 660)
    selection.mark(Mock(x_root=2871, y_root=1101))
    assert selection.desktop.click.call_args_list == [call(516, 660, 1), call(1794, 688, 1)]
    selection.owner.finish_selection.assert_called_once_with((516, 660), (1794, 688))


def test_linux_mismatch_cancels_without_button_press(monkeypatch):
    selection = live_selection(monkeypatch, [(30, 40), (50, 60), (70, 80)])
    selection.mark(Mock(x_root=826, y_root=1056))
    selection.desktop.click.assert_not_called()
    selection.owner.on_select_cancelled.assert_called_once()


@pytest.mark.parametrize("scale", [1, 1.25])
@pytest.mark.parametrize("reverse", [False, True])
def test_gnome_fractional_edges(monkeypatch, scale, reverse):
    pytest.importorskip("gi")
    from mommyclicker.linux import desktop

    selection = live_selection(monkeypatch, None)
    portal = Mock()
    monkeypatch.setattr(desktop, "Portal", lambda: portal)
    device = desktop.Desktop(Mock())
    device.session, device.node = "/session", 1
    device.frame, device.size = selection.desktop.frame, selection.desktop.size
    selection.desktop = device
    cursor = [0, 0]
    clicks = []

    def send(interface, method, params):
        x, y = params.unpack()[-2:]
        if method == "NotifyPointerMotionAbsolute":
            if not (0 <= x < 1536 and 0 <= y < 864):
                raise ValueError("Invalid position")
            cursor[:] = x, y
        elif method == "NotifyPointerMotion":
            cursor[0] += x * scale
            cursor[1] += y * scale
        elif method == "NotifyPointerButton" and y:
            clicks.append(tuple(round(v) for v in cursor))

    portal.call.side_effect = send
    selection.layer.winfo_pointerxy.side_effect = lambda: tuple(round(v * 1.6) for v in cursor)
    marks = [(1045, 1174), (2871, 1101)]
    if reverse:
        marks.reverse()
    for x, y in marks:
        selection.mark(Mock(x_root=x, y_root=y))
    assert clicks == [device.frame.map_point(x, y, 3072, 1728) for x, y in marks]
    device.click(1919, 1079, 1)
    assert clicks[-1] == (1919, 1079)


def test_wide_field_fits_around_strip():
    from mommyclicker.core.geometry import make_grid
    from mommyclicker.linux.frame import Frame
    from mommyclicker.linux.placement import placements

    grid = make_grid((15, 727), (1821, 453), (63, 30), diamond=True)
    points = [p for p in grid.points() if p not in (grid.first, grid.last)]
    assert len(points) == 438
    _, moves = placements(points, Frame(1920, 1080, b"", 0), (3072, 1728), (680, 168), 24)
    assert not moves


def test_full_screen_keeps_every_click_clear_of_stop_button():
    from mommyclicker.linux.frame import Frame
    from mommyclicker.linux.placement import placements

    points = [(x, y) for y in range(0, 1080, 25) for x in range(0, 1920, 50)]
    start, moves = placements(points, Frame(1920, 1080, b"", 0), (1920, 1080), (425, 105), 15)
    assert moves
    corner = start
    for point in points:
        corner = moves.get(point, corner)
        x, y = corner
        assert not (x <= point[0] <= x + 425 and y <= point[1] <= y + 105)
