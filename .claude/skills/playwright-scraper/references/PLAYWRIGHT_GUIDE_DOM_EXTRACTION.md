# Rendered DOM Capture with Playwright

A plain web fetch (`WebFetch`) does not run JavaScript, so on modern sites it returns a skeleton. Use a headless browser to capture the rendered DOM before analysing a site for fragments. (If the Claude in Chrome extension is connected, it works for one-off pages; Playwright is the repeatable option.)

## Install

```bash
pip install playwright
playwright install chromium
```

## `get_dom.py`

```python
import sys
from playwright.sync_api import sync_playwright

url, output = sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else "rendered.html"

with sync_playwright() as p:
    browser = p.chromium.launch()
    page = browser.new_page()
    page.goto(url, wait_until="domcontentloaded")
    page.wait_for_timeout(3000)  # let client-side rendering finish
    open(output, "w", encoding="utf-8").write(page.content())
    browser.close()
```

Run `python get_dom.py https://example.com/ example_rendered.html`.

Wait for `domcontentloaded` plus a short pause rather than `networkidle`, which can time out on pages with continuous network activity. For lazy-loaded sections, scroll the page before reading `page.content()`.
