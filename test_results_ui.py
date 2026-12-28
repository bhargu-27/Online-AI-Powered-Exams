"""Optional browser regression. Install playwright and its Chromium browser."""
import os
from pathlib import Path
import tempfile
import threading
import unittest
from unittest.mock import patch

import app
import plan
from test_coreprep import call, wav

try:
    from playwright.sync_api import sync_playwright
except ImportError:
    sync_playwright = None


@unittest.skipUnless(sync_playwright, 'Playwright is optional')
class SubmittedResults(unittest.TestCase):
    def test_older_server_and_saved_recording(self):
        with tempfile.TemporaryDirectory() as tmp, patch.object(app,'DATA',Path(tmp)), \
                patch.object(plan,'ROOT',Path(tmp)), sync_playwright() as pw:
            exe = os.getenv('COREPREP_TEST_CHROMIUM', pw.chromium.executable_path)
            if not Path(exe).is_file():
                self.skipTest('Chromium is optional')
            app.init()
            attempt = call('start',dict(mode='practice',skill=0,type='ra',form=1))
            key = attempt['id']
            clip = wav()
            call(key+'/audio/1ra1',clip)
            call(key+'/finish',dict(pos=0,rev=0))
            with app.ThreadingHTTPServer(('127.0.0.1',0),app.Handler) as server:
                threading.Thread(target=server.serve_forever,daemon=True).start()
                browser = pw.chromium.launch(executable_path=exe)
                try:
                    # Start from a fresh document just as the OAuth redirect does.
                    for state in ('welcome','connected','failed'):
                        with self.subTest(redirect=state):
                            page = browser.new_page()
                            page.set_default_timeout(3000)
                            errors = []
                            page.on('pageerror', lambda exc: errors.append(str(exc)))
                            page.goto(f'http://127.0.0.1:{server.server_port}/#{state}')
                            self.assertEqual(errors, [])
                            page.locator('[data-act="open:'+key+'"]').wait_for()
                            self.assertNotIn('#',page.url)
                            if state=='welcome':
                                page.get_by_text('Got it',exact=True).click()
                            elif state=='failed':
                                page.locator('dialog #error').wait_for()
                                page.locator('dialog [data-act="close"]').click()
                            page.locator('[data-act="open:'+key+'"]').click()
                            page.locator('summary').first.wait_for()
                            self.assertEqual(errors, [])
                            page.close()
                    for config in [dict(model='',speech=''), {}, dict(plan={}), app.config()]:
                        with self.subTest(config=config), patch.object(app,'config',return_value=config):
                            page = browser.new_page()
                            page.set_default_timeout(3000)
                            page.goto('http://127.0.0.1:'+str(server.server_port))
                            page.locator('#top [data-act="settings"]').click()
                            page.locator('dialog[open]').wait_for()
                            if 'connected' not in config.get('plan',{}):
                                self.assertIn('Close the old CorePrep terminal',page.locator('dialog').inner_text())
                            page.locator('dialog [data-act="close"]').click()
                            page.locator('[data-act="history"]').click()
                            page.locator('[data-act="open:'+key+'"]').click()
                            page.locator('summary').first.wait_for()
                            self.assertEqual(page.locator('#toast').inner_text(), '')
                            page.locator('summary').first.click()
                            audio = page.locator('details[open] audio').first
                            self.assertEqual(page.request.get('http://127.0.0.1:'+str(server.server_port)+audio.get_attribute('src')).body(),clip)
                            page.locator('#top [data-act="settings"]').click()
                            self.assertTrue(page.locator('dialog').is_visible())
                            page.close()
                finally:
                    browser.close()
                    server.shutdown()


class Launcher(unittest.TestCase):
    def test_busy_default_opens_working_feedback_server(self):
        import errno
        import json
        from urllib.request import build_opener, ProxyHandler

        original=app.LocalServer
        def busy(address, handler):
            if address[1]==8765:
                raise OSError(errno.EADDRINUSE,'busy')
            return original(address,handler)

        with tempfile.TemporaryDirectory() as tmp, patch.object(app,'DATA',Path(tmp)), \
                patch.object(plan,'ROOT',Path(tmp)), patch.object(app,'LocalServer',side_effect=busy):
            app.init()
            key=call('start',dict(mode='practice',skill=0,type='ra',form=1))['id']
            clip=wav()
            call(key+'/audio/1ra1',clip)
            call(key+'/finish',dict(pos=0,rev=0))
            with self.assertRaises(OSError):
                app.open_server(8765)
            server,fallback=app.open_server()
            self.assertTrue(fallback)
            app.init(recover=False)
            with server:
                threading.Thread(target=server.serve_forever,daemon=True).start()
                try:
                    url='http://127.0.0.1:'+str(server.server_port)+'/api/'
                    opener=build_opener(ProxyHandler({}))
                    with opener.open(url+'home',timeout=5) as res:
                        home=json.load(res)
                    self.assertIn('connected',home['config']['plan'])
                    self.assertEqual(home['history'][0]['id'],key)
                    with opener.open(url+key+'/audio/1ra1',timeout=5) as res:
                        self.assertEqual(res.read(),clip)
                finally:
                    server.shutdown()
