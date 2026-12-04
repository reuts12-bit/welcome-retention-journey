#!/usr/bin/env python3
"""Turn the filled report.html into the final PDF with a Chromium browser.

Usage: python3 make_pdf.py filled-report.html report.pdf
Always writes a self-contained HTML next to the PDF (portrait embedded).
Exit code 2 means no browser could print it: deliver that HTML file instead.
"""
import base64, os, shutil, subprocess, sys, tempfile
from pathlib import Path

BROWSERS = [
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge",
    "/Applications/Chromium.app/Contents/MacOS/Chromium",
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    "google-chrome", "chromium", "chromium-browser", "microsoft-edge",
]


def main():
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    source, pdf = Path(sys.argv[1]), Path(sys.argv[2]).resolve()
    html = source.read_text(encoding="utf-8")
    if "{{" in html:
        sys.exit("The report still has {{placeholders}}. Fill or remove them first.")
    portrait = Path(__file__).with_name("reut.png")
    if portrait.exists():
        data = base64.b64encode(portrait.read_bytes()).decode()
        html = html.replace('src="reut.png"', f'src="data:image/png;base64,{data}"')
    pdf.parent.mkdir(parents=True, exist_ok=True)
    final_html = pdf.with_suffix(".html")
    final_html.write_text(html, encoding="utf-8")

    browser = next((b for b in BROWSERS if os.path.exists(b) or shutil.which(b)), None)
    if browser:
        pdf.unlink(missing_ok=True)
        with tempfile.TemporaryDirectory() as profile:
            try:
                subprocess.run(
                    [browser, "--headless", "--disable-gpu", f"--user-data-dir={profile}",
                     "--no-pdf-header-footer", "--virtual-time-budget=8000",
                     f"--print-to-pdf={pdf}", final_html.as_uri()],
                    capture_output=True, timeout=90,
                )
            except (OSError, subprocess.TimeoutExpired):
                pass
        if pdf.exists() and pdf.stat().st_size:
            print(f"PDF: {pdf}")
            return
    print(f"No browser could print the PDF. Deliver this file: {final_html}")
    sys.exit(2)


if __name__ == "__main__":
    main()
