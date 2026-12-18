"""Исполняемый Python-архив для Linux с оформлением и журналом версии."""

from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "dist" / "mommyClicker-linux-x64"

LAUNCH = """from tempfile import TemporaryDirectory
from zipfile import ZipFile
from pathlib import Path
import sys
from mommyclicker import changelog, paths

with TemporaryDirectory(prefix="mommyClicker-") as directory:
    with ZipFile(sys.argv[0]) as package:
        for name in package.namelist():
            if name.startswith("mommyclicker/assets/") or name == "CHANGELOG.md":
                package.extract(name, directory)
    paths.ASSETS = Path(directory) / "mommyclicker/assets"
    changelog.CHANGELOG = Path(directory) / "CHANGELOG.md"
    from mommyclicker.main import main
    main()
"""


def build():
    OUT.parent.mkdir(exist_ok=True)
    OUT.write_bytes(b"#!/usr/bin/python3\n")
    with ZipFile(OUT, "a", compression=ZIP_DEFLATED) as package:
        package.writestr("__main__.py", LAUNCH)
        package.write(ROOT / "CHANGELOG.md", "CHANGELOG.md")
        for path in sorted((ROOT / "mommyclicker").rglob("*")):
            if path.is_file() and path.suffix in {".py", ".png", ".ttf", ".txt"}:
                package.write(path, path.relative_to(ROOT))
    OUT.chmod(0o755)
    print(OUT)


if __name__ == "__main__":
    build()
