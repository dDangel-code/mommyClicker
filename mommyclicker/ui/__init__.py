import sys

if sys.platform == "linux":
    from mommyclicker.linux import windows as win
else:
    from mommyclicker.ui import win as win
