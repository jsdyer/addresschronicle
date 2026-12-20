"""Exercise the built archive at a project subpath in Chromium."""
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
import os
from pathlib import Path
import shutil
import tempfile
import threading
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]


class QuietHandler(SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


def main():
    screenshots = ROOT / "browser-checks"
    screenshots.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory() as temporary:
        shutil.copytree(ROOT / "dist", Path(temporary) / "example-tool")
        server = ThreadingHTTPServer(("127.0.0.1", 0), partial(QuietHandler, directory=temporary))
        threading.Thread(target=server.serve_forever, daemon=True).start()
        try:
            with sync_playwright() as p:
                browser = p.chromium.launch(executable_path=os.environ.get("CHROMIUM_EXECUTABLE"))
                page = browser.new_page(viewport={"width": 1280, "height": 1000})
                errors = []
                page.on("pageerror", lambda error: errors.append(str(error)))
                page.goto(f"http://127.0.0.1:{server.server_port}/example-tool/")
                page.locator("#edition option[value='31383021405025']").wait_for(state="attached")
                page.locator("#edition").select_option("31383021405025")
                page.locator("#query").fill("520 Granville")
                page.locator("#search-button").click()
                page.locator("#results .card").first.wait_for()
                assert "520 Granville" in page.locator("#results").inner_text()
                assert "/page/n11/mode/1up" in page.locator("#results .links a").first.get_attribute("href")
                toggle=page.locator("#results .context-switch").first
                toggle.click()
                assert toggle.get_attribute("aria-expanded")=="true"
                assert page.locator("#results .neighbours:visible").count()>0
                toggle.click()
                assert page.locator("#results .neighbours:visible").count()==0
                page.locator("#results button[aria-pressed]").first.click()
                page.locator("#show-saved").click()
                assert not page.locator("#results .neighbours").count()
                assert page.evaluate("""!('before' in JSON.parse(localStorage.getItem('coolcode:addresschronicle:evidence'))[0])""")
                page.locator("#back-results").click()
                assert "520 Granville" in page.locator("#results-title").inner_text()
                page.reload()
                page.locator("#show-saved").click()
                assert page.locator("#results .card").count() == 1
                with page.expect_download() as download:
                    page.locator("#export").click()
                assert download.value.suggested_filename.endswith(".csv")
                page.locator("#clear-saved").click()
                assert "No evidence saved" in page.locator("#results").inner_text()
                page.locator("#city").select_option("Halifax")
                page.locator("#edition").select_option("cihm_36247")
                page.locator("#query").fill("Barrington")
                page.locator("#search-button").click()
                page.locator("#results .card").first.wait_for()
                assert "Barrington" in page.locator("#results").inner_text()
                page.screenshot(path=str(screenshots / "desktop.png"), full_page=True)
                page.set_viewport_size({"width": 390, "height": 844})
                assert page.evaluate("document.documentElement.scrollWidth <= window.innerWidth")
                page.screenshot(path=str(screenshots / "mobile.png"), full_page=True)
                page.set_viewport_size({"width":320,"height":740})
                for label,scan in [
                    ('Montréal · 156 Notre Dame','cihm_36990/page/n159'),
                    ('Toronto · Adam Miller','cihm_32439/page/n126'),
                    ('Winnipeg · Boyd the baker','P000921-2-10/page/n80'),
                ]:
                    page.get_by_role('button',name=label).click()
                    page.locator(f'#results a[href*="{scan}/mode/1up"]').first.wait_for()
                    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
                # Filter only the retained matches and export the same set.
                page.get_by_role('button',name='Montréal · 156 Notre Dame').click()
                tab=page.locator('#timeline [data-edition="cihm_36992"]')
                tab.click()
                assert tab.get_attribute('aria-pressed')=='true'
                assert page.locator('#results .card').count()>0
                assert all('1844' in m for m in page.locator('#results .meta').all_text_contents())
                with page.expect_download() as selected:
                    page.locator('#export').click()
                text=Path(selected.value.path()).read_text()
                assert 'cihm_36992' in text and 'cihm_36990' not in text
                page.locator('#timeline [data-edition="all"]').click()
                page.locator('#results a[href*="cihm_36990/page/n159/"]').first.wait_for()
                page.locator('#volumes .use-volume').first.click()
                assert page.locator('#edition').input_value()!='all'
                assert page.locator('#query').evaluate('node=>document.activeElement===node')
                assert '156' not in page.url
                assert page.evaluate("document.documentElement.scrollWidth<=window.innerWidth")
                assert not errors, errors
                probe = browser.new_page(viewport={"width":390,"height":844})
                probe.goto(f"http://127.0.0.1:{server.server_port}/example-tool/")
                probe.get_by_role("link",name="Vancouver City Hall assessments",exact=True).click()
                assert probe.locator('link[rel="canonical"]').get_attribute("href").endswith("/vancouver-city-hall/")
                probe.locator('#from').select_option('2025')
                probe.locator('#to').select_option('2006')
                assert 'Change from 2025 to 2006' in probe.locator('#change').inner_text()
                assert 'to=2006' in probe.url
                assert probe.locator('tbody tr').count() >= 21
                assert '014-570-505' in probe.locator('main').inner_text()
                assert probe.evaluate("document.documentElement.scrollWidth <= innerWidth")
                probe.screenshot(path=str(ROOT / "browser-checks" / "vancouver-city-hall-mobile.png"))
                probe.close()
                browser.close()
            print("Browser checks passed: subpath, real directory searches, exact scan, saved evidence, CSV and mobile layout")
        finally:
            server.shutdown()


if __name__ == "__main__":
    main()
