"""Create a private, relocatable Windows bundle from the local conda Qt installation."""
from pathlib import Path
import shutil
import subprocess
import sys

import psutil
from PySide6.QtCore import QLibraryInfo as QtPaths
from PySide6.QtWidgets import QApplication
from PySide6.QtWebEngineWidgets import QWebEngineView
from PySide6.QtWebChannel import QWebChannel

from build_offline import build_demo

root = Path(__file__).resolve().parents[1]
output = root / "dist/EarthMate"
runtime = output / "runtime"
base = Path(sys.base_prefix)
site = base / "Lib/site-packages"
bin_dir = base / "Library/bin"
qt = Path(QtPaths.path(QtPaths.LibraryExecutablesPath))
data = Path(QtPaths.path(QtPaths.DataPath))
plugins = Path(QtPaths.path(QtPaths.PluginsPath))


def copy(source, target=None):
    target = runtime / (target or source.name)
    target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(source, target)


def build():
    if sys.platform != "win32" or not (bin_dir / "Qt6WebEngineCore.dll").exists():
        raise SystemExit("Use the Windows conda Python environment containing PySide6 and Qt WebEngine.")
    app = QApplication(["EarthMate"])
    view = QWebEngineView()
    channel = QWebChannel(view)
    import ssl, ctypes, pydantic, lzma, bz2, decimal, sqlite3, uuid, pyexpat, unicodedata
    ssl.create_default_context()
    for file in ["python.exe", "pythonw.exe", "python3.dll", "LICENSE_PYTHON.txt"]:
        copy(base / file)
    for pattern in ["vcruntime*.dll", "msvcp140*.dll", "concrt140.dll"]:
        for path in base.glob(pattern):
            copy(path)
    for path in (base / "DLLs").glob("*.pyd"):
        if "test" not in path.name and path.stem not in {"_tkinter", "xxlimited", "xxlimited_35"}:
            copy(path)
    # Retain the original dynamic libraries alongside the interpreter.
    for entry in psutil.Process().memory_maps():
        path = Path(entry.path)
        if path.parent in (base, bin_dir) and path.suffix.lower() == ".dll":
            copy(path)
    for name in ["libssl-3-x64.dll", "libcrypto-3-x64.dll", "opengl32sw.dll", "Qt6WebChannel.dll"]:
        copy(bin_dir / name)

    for item in (base / "Lib").iterdir():
        if item.name in ("site-packages", "test", "idlelib", "turtledemo", "ensurepip", "tkinter", "venv"):
            continue
        for path in (item.rglob("*.py") if item.is_dir() else [item]):
            if path.suffix == ".py":
                copy(path, path.relative_to(base))
    for package in ["pydantic", "pydantic_core", "typing_inspection", "annotated_types", "shiboken6", "PySide6"]:
        for path in (site / package).rglob("*"):
            if path.suffix not in (".py", ".pyd") or not path.is_file():
                continue
            if package == "PySide6" and (path.parent != site / package or
                    (path.suffix == ".pyd" and path.name.split(".")[0] not in {
                        "QtCore", "QtGui", "QtWidgets", "QtNetwork", "QtPrintSupport",
                        "QtWebChannel", "QtWebEngineCore", "QtWebEngineWidgets"})):
                continue
            copy(path, path.relative_to(site))
    copy(site / "typing_extensions.py")
    for pkg in ["pydantic", "pydantic_core", "typing_inspection", "typing_extensions", "annotated_types", "shiboken6", "PySide6"]:
        for info in site.glob(pkg + "-*.dist-info"):
            for path in info.rglob("*"):
                if path.is_file() and (path.name.startswith("LICENSE") or path.name == "METADATA"):
                    copy(path, Path("licenses") / path.relative_to(site))
    version = f"{sys.version_info.major}{sys.version_info.minor}"
    (runtime / f"python{version}._pth").write_text(".\nLib\nreading-assist\n", encoding="ascii")
    (runtime / "qt.conf").write_text(
        "[Paths]\nPrefix=.\nPlugins=plugins\nLibraryExecutables=.\nData=.\nTranslations=translations\n",
        encoding="ascii")
    copy(qt / "QtWebEngineProcess.exe")
    for path in (data / "resources").glob("*"):
        if path.is_file():
            copy(path, Path("resources") / path.name)
    for locale in ["en-US", "zh-CN", "zh-TW", "id", "vi"]:
        relative = Path("translations/qtwebengine_locales") / (locale + ".pak")
        copy(data / relative, relative)
    for file in ["platforms/qwindows.dll", "styles/qmodernwindowsstyle.dll", "imageformats/qico.dll", "imageformats/qjpeg.dll"]:
        copy(plugins / file, Path("plugins") / file)

    for file in ["desktop.py", "desktop.js", "smoke_qt.py", "assist.py", "provider.py", "render.py", "service.py",
                 "curriculum.py", "curriculum.json", "practice.json", "learning-core.js", "study.js", "study.css",
                 "language-picker.js", "language-picker.css",
                 "sample.json", "paragraphs.json", "video.css", "bridge.js", "earthmate.ico",
                 "campus.png", "campus-demo.webm"]:
        relative = Path("reading-assist") / file
        copy(root / relative, relative)
    relative = "desktop-reader/EarthMate-V2-Immersive.html"
    copy(root / relative, relative)
    (root / "build").mkdir(exist_ok=True)
    (root / "build/app.rc").write_text('1 ICON "reading-assist/earthmate.ico"\n', encoding="ascii")
    subprocess.run(["windres", "build/app.rc", "-O", "coff", "-o", "build/app.res"], cwd=root, check=True)
    subprocess.run(["gcc", "-Os", "-s", "-mwindows", "packaging/launcher.c", "build/app.res",
                    "-o", "dist/EarthMate/EarthMate.exe"], cwd=root, check=True)
    shutil.copy2(root / "packaging/使用说明.txt", output / "使用说明.txt")
    build_demo(output)
    print(output / "EarthMate.exe")


if __name__ == "__main__":
    build()
