import os
import time

from playwright.sync_api import sync_playwright
from prometheus_client import Gauge, start_http_server

ok = Gauge("probe_generate_success", "Generate click created a job")
start_http_server(9100)
with sync_playwright() as p:
    browser = p.chromium.launch()
    while True:
        page = browser.new_page()
        try:
            page.goto("http://edge")
            page.fill("#email", "probe@example.test")
            page.fill("#password", os.environ["SEED_PASSWORD"])
            page.click("#login")
            with page.expect_response(lambda r: r.url.endswith("/api/generate"), timeout=15000) as result:
                page.click("#generate")
            ok.set(1 if result.value.status == 202 else 0)
            print("probe status", result.value.status, flush=True)
        except Exception as error:
            ok.set(0)
            print("probe failed:", str(error).splitlines()[0], flush=True)
        finally:
            page.close()
        time.sleep(60)
