"""EarthMate Qt desktop client. No web server or listening socket."""
import json
import os
import sys
import threading

from PySide6.QtCore import (
    QEvent, QBuffer, QByteArray, QFile, QIODevice, QObject, Property, QSettings,
    QUrl, Signal, Slot, Qt,
)
from PySide6.QtGui import QDesktopServices, QIcon, QKeySequence
from PySide6.QtWidgets import (
    QApplication, QDialog, QDialogButtonBox, QFormLayout, QLabel, QLineEdit,
    QMainWindow, QMessageBox,
)
from PySide6.QtWebChannel import QWebChannel
from PySide6.QtWebEngineCore import (
    QWebEnginePage, QWebEngineProfile, QWebEngineSettings,
    QWebEngineUrlRequestJob, QWebEngineUrlScheme, QWebEngineUrlSchemeHandler,
)
from PySide6.QtWebEngineWidgets import QWebEngineView

from curriculum import SOURCES
from provider import ModelConfig, model_config
from render import FILE, ROOT, render
from service import Selection, answer

HOME = "earthmate://reader/"
DEEPSEEK = "https://api.deepseek.com"


def register_scheme():
    scheme = QWebEngineUrlScheme(b"earthmate")
    scheme.setSyntax(QWebEngineUrlScheme.Syntax.Host)
    scheme.setFlags(QWebEngineUrlScheme.Flag.SecureScheme)
    QWebEngineUrlScheme.registerScheme(scheme)


def document():
    source = (ROOT.parent / FILE).read_text(encoding="utf8")
    channel = QFile(":/qtwebchannel/qwebchannel.js")
    if not channel.open(QIODevice.OpenModeFlag.ReadOnly):
        raise RuntimeError("Qt WebChannel 不可用")
    js = bytes(channel.readAll()).decode() + "\n" + (ROOT / "desktop.js").read_text(encoding="utf8")
    head = """<meta http-equiv="Content-Security-Policy"
        content="default-src 'none'; img-src 'self' data:; media-src 'self';
                 style-src 'unsafe-inline'; script-src 'unsafe-inline'; base-uri 'none'; form-action 'none'">
        <script>""" + js + "</script>"
    return render(source).replace("</head>", head + "</head>").encode()


class Assets(QWebEngineUrlSchemeHandler):
    media = {
        "/api/v1/animation/poster": ("campus.png", b"image/png"),
        "/api/v1/animation/campus": ("campus-demo.webm", b"video/webm"),
    }

    def __init__(self, parent):
        super().__init__(parent)
        self.html = QByteArray(document())

    def requestStarted(self, job):
        url = job.requestUrl()
        if url.host() != "reader" or job.requestMethod() != b"GET":
            return job.fail(QWebEngineUrlRequestJob.Error.RequestDenied)
        if url.path() == "/":
            device = QBuffer(job)
            device.setData(self.html)
            mime = b"text/html"
        elif url.path() in self.media:
            name, mime = self.media[url.path()]
            device = QFile(str(ROOT / name), job)
        else:
            return job.fail(QWebEngineUrlRequestJob.Error.UrlNotFound)
        if not device.open(QIODevice.OpenModeFlag.ReadOnly):
            return job.fail(QWebEngineUrlRequestJob.Error.RequestFailed)
        job.reply(mime, device)


class ReadingBridge(QObject):
    answered = Signal(int, str)
    modeChanged = Signal()

    def __init__(self, parent, config):
        super().__init__(parent)
        self.config = config
        self.slots = threading.BoundedSemaphore(3)

    @Property(bool, notify=modeChanged)
    def online(self):
        return self.config is not None

    @Slot(int, str)
    def ask(self, request_id, payload):
        if len(payload) > 8192 or not self.slots.acquire(blocking=False):
            self.answered.emit(request_id, "")
            return
        # Capture the current configuration, even if the dialog changes during a request.
        config = self.config

        def work():
            try:
                result = answer(Selection.model_validate_json(payload), config)
                data = json.dumps(result, ensure_ascii=False)
            except Exception:
                data = ""
            finally:
                self.slots.release()
            try:
                self.answered.emit(request_id, data)
            except RuntimeError:
                pass  # The window closed during an outstanding network request.

        threading.Thread(target=work, daemon=True).start()


class ReaderPage(QWebEnginePage):
    def acceptNavigationRequest(self, url, kind, main_frame):
        return main_frame and url.toString().split("#", 1)[0] == HOME


class Window(QMainWindow):
    def __init__(self, profile, *, config=None, testing=False):
        super().__init__()
        self.setWindowTitle("地球同桌 · EarthMate")
        self.setMinimumSize(720, 500)
        screen = self.screen().availableGeometry()
        self.resize(min(1440, int(screen.width() * .92)), min(940, int(screen.height() * .9)))
        self.settings_store = None if testing else QSettings()
        if self.settings_store and self.settings_store.contains("geometry"):
            self.restoreGeometry(self.settings_store.value("geometry"))

        self.view = QWebEngineView(self)
        self.setCentralWidget(self.view)
        self.page = ReaderPage(profile, self.view)
        self.view.setPage(self.page)
        self.page.settings().setAttribute(QWebEngineSettings.WebAttribute.LocalContentCanAccessFileUrls, False)
        self.page.settings().setAttribute(QWebEngineSettings.WebAttribute.PlaybackRequiresUserGesture, False)
        self.page.newWindowRequested.connect(self.open_external)
        self.view.setContextMenuPolicy(Qt.ContextMenuPolicy.NoContextMenu)
        self.channel = QWebChannel(self.page)
        self.bridge = ReadingBridge(self.channel, config)
        self.channel.registerObject("reader", self.bridge)
        self.page.setWebChannel(self.channel)
        self.menus()
        self.view.loadFinished.connect(self.loaded)
        self.view.load(QUrl(HOME))

    @Slot(bool)
    def loaded(self, ok):
        if not ok and self.settings_store:
            QMessageBox.warning(self, "阅读器未能启动", "请确认应用文件夹完整，并重新打开地球同桌。")

    def open_external(self, request):
        url = request.requestedUrl()
        references = {source["url"] for source in SOURCES.values() if "url" in source}
        references.add("https://publish.get.com.tw/BookPre_pdf/67MU020702-1.PDF#page=1")
        if request.isUserInitiated() and any(url == QUrl(ref) for ref in references):
            QDesktopServices.openUrl(url)

    def menus(self):
        bar = self.menuBar()
        bar.setStyleSheet("""
            QMenuBar { background: #f5f8fc; color: #273b59; padding: 2px 6px;
                       border-bottom: 1px solid #e1e8f0; font-size: 13px; }
            QMenuBar::item { padding: 5px 10px; border-radius: 5px; }
            QMenuBar::item:selected { color: #165fc7; background: #dfebff; }
        """)
        nav = bar.addMenu("导航")

        def action(menu, name, key, fn):
            item = menu.addAction(name)
            item.setShortcut(QKeySequence(key))
            item.triggered.connect(fn)

        action(nav, "首页", "Alt+Home", lambda: self.view.setUrl(QUrl(HOME + "#home")))
        action(nav, "课程书架", "Ctrl+B", lambda: self.view.setUrl(QUrl(HOME + "#shelf")))
        action(nav, "阅读《机会成本》", "Ctrl+1", lambda: self.view.setUrl(QUrl(HOME + "#read/econ")))
        nav.addSeparator()
        action(nav, "后退", "Alt+Left", self.view.back)
        action(nav, "前进", "Alt+Right", self.view.forward)
        nav.addSeparator()
        action(nav, "退出", "Ctrl+Q", self.close)
        display = bar.addMenu("视图")
        action(display, "放大", "Ctrl+=", lambda: self.zoom(.1))
        action(display, "缩小", "Ctrl+-", lambda: self.zoom(-.1))
        action(display, "还原缩放", "Ctrl+0", lambda: self.view.setZoomFactor(1))
        action(display, "切换全屏", "F11", lambda: self.showNormal() if self.isFullScreen() else self.showFullScreen())
        self.mode = bar.addAction("")
        self.mode.setShortcut(QKeySequence("Ctrl+,"))
        self.mode.triggered.connect(self.configure)
        self.bridge.modeChanged.connect(self.refresh_mode)
        self.refresh_mode()

    def zoom(self, delta):
        self.view.setZoomFactor(max(.7, min(1.8, self.view.zoomFactor() + delta)))

    def refresh_mode(self):
        self.mode.setText("小桌设置 · " + ("已配置 AI" if self.bridge.online else "教材示例"))

    def configure(self):
        dialog = QDialog(self)
        dialog.setWindowTitle("小桌设置")
        form = QFormLayout(dialog)
        form.setContentsMargins(24, 22, 24, 22)
        form.setSpacing(14)
        form.addRow(QLabel("<b>DeepSeek 伴读</b>"))
        form.addRow(QLabel("点击 AI 解释或核对时，会发送选文、前文和本次输入。\n整段解读还会附上所选教材案例，不含测验记录。\n使用模型可能产生费用。密钥仅在本次运行中有效。"))
        config = self.bridge.config
        model = QLineEdit(config.model if config and config.base_url == DEEPSEEK else "deepseek-flash")
        key = QLineEdit()
        key.setEchoMode(QLineEdit.EchoMode.Password)
        key.setPlaceholderText("输入 DeepSeek API Key")
        form.addRow("模型名称", model)
        form.addRow("API 密钥", key)
        buttons = QDialogButtonBox()
        offline = buttons.addButton("使用教材示例", QDialogButtonBox.ButtonRole.ActionRole)
        buttons.addButton("取消", QDialogButtonBox.ButtonRole.RejectRole)
        enable = buttons.addButton("启用 AI", QDialogButtonBox.ButtonRole.AcceptRole)
        enable.setEnabled(False)

        def validate():
            values = [w.text().strip() for w in (model, key)]
            enable.setEnabled(all(v and v.isascii() and v.isprintable() and ' ' not in v for v in values))

        model.textChanged.connect(validate)
        key.textChanged.connect(validate)
        buttons.accepted.connect(dialog.accept)
        buttons.rejected.connect(dialog.reject)
        offline.clicked.connect(lambda: dialog.done(2))
        form.addRow(buttons)
        result = dialog.exec()
        if result:
            self.bridge.config = ModelConfig(DEEPSEEK, model.text().strip(), key.text().strip()) if result == 1 else None
            self.bridge.modeChanged.emit()
        key.clear()
        dialog.deleteLater()

    def closeEvent(self, event):
        if self.settings_store and not self.isFullScreen():
            self.settings_store.setValue("geometry", self.saveGeometry())
        super().closeEvent(event)


def run():
    config = model_config()
    # Keep the key out of Qt WebEngine child processes.
    os.environ.pop("EARTHMATE_API_KEY", None)
    register_scheme()
    app = QApplication([sys.argv[0]])
    app.styleHints().setColorScheme(Qt.ColorScheme.Light)
    app.setOrganizationName("EarthMate")
    app.setApplicationName("EarthMate")
    if sys.platform == "win32":
        import ctypes
        ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID("EarthMate.Reader")
    app.setWindowIcon(QIcon(str(ROOT / "earthmate.ico")))
    profile = QWebEngineProfile("Reader", app)
    assets = Assets(profile)
    profile.installUrlSchemeHandler(b"earthmate", assets)
    window = Window(profile, config=config)
    window.show()
    code = app.exec()
    window.deleteLater()
    app.sendPostedEvents(None, QEvent.Type.DeferredDelete)
    profile.deleteLater()
    app.sendPostedEvents(None, QEvent.Type.DeferredDelete)
    return code


if __name__ == "__main__":
    sys.exit(run())
