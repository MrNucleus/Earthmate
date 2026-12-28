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

        def click(selector):
            js(f"""document.querySelector('{selector}').click()""")

        def keypress(key):
            js(f"""document.activeElement.dispatchEvent(new KeyboardEvent('keydown',
                    {{key:'{key}',bubbles:true,cancelable:true}}))""")

        click("#language-trigger")
        wait_for("$('language-menu').matches(':popover-open') && document.activeElement.dataset.lang==='vi'")
        keypress("Home")
        keypress("Enter")
        wait_for("loadLocal('lang','')==='en' && document.querySelector('.paragraph-guide[lang=en]')")
        click("#language-trigger")
        wait_for("document.activeElement.dataset.lang==='en'")
        keypress("Escape")
        wait_for("!$('language-menu').matches(':popover-open') && !$('mate').hidden")
        click("#language-trigger")
        click("#language-menu [data-lang=id]")
        wait_for("document.querySelector('#language-menu [aria-selected=true]').dataset.lang==='id'")
        print("PASS reader language picker, keyboard selection, dismissal and saved preference")

        click("#st-open")
        wait_for("$('st-dialog').open && document.querySelector('.st-paras [data-pid=P03]')")
        for source, host in (("in", "ncert.nic.in"), ("id", "elibs.unigres.ac.id"), ("th", "eportfolio.dusit.ac.th")):
            click(f"[data-book={source}]")
            wait_for(f"document.querySelector('.st-example a').hostname==='{host}' && study.edition()==='{source}'")
            click("#st-challenge")
            click('[data-choice="0"]')
            wait_for("document.querySelector('.st-mini .st-right:disabled') && !loadLocal('econ.practice.v1',[]).length")
            click("#st-challenge")
        click(".st-paras [data-pid=P05]")
        click("[data-original=P05]")
        wait_for("!$('st-dialog').open && selected.id==='P05' && document.querySelector('.st-entry').textContent.includes('泰国')")
        print("PASS region sources, paragraph navigation and linked tutor card")

        click(".st-entry [data-open=lab]")
        wait_for("$('st-cost').textContent==='¥ 50'")
        click(".st-switch [data-preset=P03]")
        wait_for("$('st-cost').textContent==='¥ 80'")
        click("[data-param=overlap]")
        wait_for("$('st-cost').textContent==='¥ 130'")
        js("""{const a=document.querySelector('[data-param=a]'); a.value=125;
               a.dispatchEvent(new Event('input',{bubbles:true}))}""")
        wait_for("$('st-cost').textContent==='¥ 175'")
        click(".st-switch [data-preset=P06]")
        wait_for("$('st-cost').textContent==='信息不足' && document.querySelector('[data-param=a]').disabled")
        print("PASS interactive lab, presets, slider and unknown value")

        click("#st-dialog nav [data-tab=quiz]")
        for lang in ("zh", "en", "vi", "id", "th"):
            js(f"""$('st-lang').value='{lang}'; $('st-lang').dispatchEvent(new Event('change',{{bubbles:true}}))""")
            wait_for(f"document.querySelectorAll('.st-options[lang={lang}] button').length===3")
        click("#st-lang-trigger")
        wait_for("document.activeElement.dataset.lang==='th'")
        keypress("ArrowUp")
        keypress("Enter")
        wait_for("document.querySelector('.st-options[lang=id]') && document.activeElement.id==='st-lang-trigger'")
        click("#st-lang-trigger")
        wait_for("document.activeElement.dataset.lang==='id'")
        keypress("Escape")
        wait_for("$('st-dialog').open && !$('st-lang-menu').matches(':popover-open')")
        click("#st-lang-trigger")
        click("#st-lang-menu [data-lang=th]")
        wait_for("loadLocal('practiceLang','')==='th' && loadLocal('lang','')==='id'")
        print("PASS quiz language picker, focus, independent preferences and dialog dismissal")
        click('[data-pick="1"]')
        wait_for("document.querySelector('.st-wrong:disabled') && loadLocal('econ.practice.v1',[]).length===1")
        click("#st-next")
        wait_for("document.querySelector('.st-question .st-kicker').textContent.includes('P06 · 概念迁移')")
        click('[data-pick="0"]')
        wait_for("document.querySelector('.st-advice').textContent.includes('中文表达')")
        click("#st-replay")
        wait_for("$('st-cost').textContent==='信息不足' && $('st-pay-b').textContent==='¥ 70'")
        click("#st-dialog nav [data-tab=quiz]")
        wait_for("document.querySelector('.st-right:disabled') && loadLocal('econ.practice.v1',[]).length===2")
        window.view.reload()
        wait_for("document.querySelector('#st-open') && !$('st-dialog')")
        click("#st-open")
        wait_for("study.edition()==='th'")
        click("#st-dialog nav [data-tab=quiz]")
        wait_for("$('st-lang').value==='th' && loadLocal('econ.practice.v1',[]).length===2")
        for _ in range(10):
            click('[data-pick="0"]')
            click("#st-next")
        wait_for("loadLocal('econ.practice.v1',[]).length===12 && document.querySelector('.st-question [data-pid=P06]')")
        click("#st-reset")
        click("#st-cancel")
        wait_for("loadLocal('econ.practice.v1',[]).length===12")
        click("#st-reset")
        click("#st-confirm")
        wait_for("loadLocal('econ.practice.v1',[]).length===0 && document.querySelector('.st-metric b').textContent==='待测'")
        print("PASS 12 questions, five languages, dual feedback, persistence and reset")
    finally:
        window.close()
        window.deleteLater()
        app.sendPostedEvents(None, QEvent.Type.DeferredDelete)
        profile.deleteLater()
        app.sendPostedEvents(None, QEvent.Type.DeferredDelete)


if __name__ == "__main__":
    check()
