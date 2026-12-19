"""Offline end-to-end test with a disposable Qt profile. No model requests."""
import os
import sys
import time

from PySide6.QtCore import QEvent, QEventLoop, QTimer, QUrl
from PySide6.QtWidgets import QApplication, QLineEdit
from PySide6.QtWebEngineCore import QWebEngineProfile

from desktop import Assets, HOME, Window, register_scheme


def check():
    os.environ.pop("EARTHMATE_API_KEY", None)
    register_scheme()
    app = QApplication([sys.argv[0]])
    profile = QWebEngineProfile(app)
    assets = Assets(profile)
    profile.installUrlSchemeHandler(b"earthmate", assets)
    window = Window(profile, testing=True)
    window.resize(1280, 800)
    window.show()

    def js(code):
        loop = QEventLoop()
        values = []

        def done(value):
            values.append(value)
            loop.quit()

        timer = QTimer()
        timer.setSingleShot(True)
        timer.timeout.connect(loop.quit)
        timer.start(4000)
        window.page.runJavaScript(code, 0, done)
        if not values:
            loop.exec()
        if not values:
            raise TimeoutError(code)
        return values[0]

    def wait_for(expr, timeout=8):
        deadline = time.monotonic() + timeout
        while time.monotonic() < deadline:
            if js("Boolean(" + expr + ")"):
                return
            loop = QEventLoop()
            QTimer.singleShot(100, loop.quit)
            loop.exec()
        raise AssertionError(expr)

    try:
        wait_for("document.querySelector('#books .book')")
        window.view.setUrl(QUrl(HOME + "#read/econ/P03"))
        wait_for("document.querySelectorAll('.em-paragraph').length===6")
        js("document.querySelector('#P03 .word').dispatchEvent(new PointerEvent('pointerup',{bubbles:true,button:0}))")
        wait_for("!document.getElementById('mate').hidden && !document.querySelector('#mate video')")
        js("document.querySelector('.guidance button:last-of-type').click()")
        wait_for("document.querySelector('.guidance [aria-live] strong')")
        print("PASS selection, offline QWebChannel response")

        def set_model():
            dialog = app.activeModalWidget()
            model, key = dialog.findChildren(QLineEdit)
            model.setText("test-only")
            key.setText("not-a-real-key")
            dialog.accept()

        QTimer.singleShot(100, set_model)
        window.configure()
        wait_for("document.querySelector('#mate header small').textContent.includes('AI')")
        QTimer.singleShot(100, lambda: app.activeModalWidget().done(2))
        window.configure()
        wait_for("document.querySelector('#mate header small').textContent==='Demo'")
        print("PASS native settings and return to example mode")
        js("document.querySelector('#P03 .em-paragraph').click()")
        wait_for("document.querySelector('.paragraph-guide').textContent.includes('80')")
        js("document.querySelector('.film-jump').click()")
        wait_for("document.querySelector('video').currentTime>0.15")
        js("document.querySelector('video').currentTime=6")
        wait_for("document.querySelector('.film-notes p').textContent.includes('80')")
        js("document.querySelector('#closeMate').click()")
        wait_for("document.querySelector('video').paused")
        print("PASS P03 video, subtitles, pause")
        js("document.querySelector('#P05 .em-paragraph').click()")
        wait_for("document.querySelector('.paragraph-guide').textContent.includes('50')")
        js("document.querySelector('.film-jump').click()")
        wait_for("document.querySelector('video').currentTime>0.15")
        js("document.querySelector('video').currentTime=6")
        wait_for("document.querySelector('.film-notes p').textContent.includes('50')")
        print("PASS P05 video and subtitles")
        js("""$('draft').value='80';$('draft').dispatchEvent(new Event('input'));
              $('responses').querySelector('form').requestSubmit()""")
        wait_for("document.querySelector('.check [aria-live] strong')?.textContent.includes('no AI evaluation')")
        print("PASS offline check clearly labelled as a sample")
        for lang in ("zh", "en", "id", "vi"):
            js(f"$('language').value='{lang}';$('language').dispatchEvent(new Event('change'))")
            wait_for(f"document.querySelector('.paragraph-guide[lang={lang}]')")
        js("document.querySelector('#P05 [data-save]').click()")
        wait_for("loadLocal('saved',[]).includes('P05') && loadLocal('lang','')==='vi'")
        js("document.querySelector('#P06 .em-paragraph').click()")
        wait_for("document.querySelector('#mate .paragraph-guide') && !document.querySelector('#mate video')")
        print("PASS language switching, bookmarks and P06 without video")
    finally:
        window.close()
        window.deleteLater()
        app.sendPostedEvents(None, QEvent.Type.DeferredDelete)
        profile.deleteLater()
        app.sendPostedEvents(None, QEvent.Type.DeferredDelete)


if __name__ == "__main__":
    check()
