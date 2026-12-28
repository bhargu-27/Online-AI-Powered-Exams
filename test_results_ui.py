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
