"""vn-bizdoc: draw report figures as SVG and render them to PNG (2x) with a headless browser.

Standard library only (Python 3.8+). Needs Chrome, Chromium or Edge; set BROWSER_BIN to override.

    from svgfig import Fig, PALETTE as C
    f = Fig(1000, 200)
    f.box(20, 60, 240, 80, ["Tiêu đề", "dòng phụ"], fill=C["lblue"], stroke=C["blue"])
    f.arrow([(260, 100), (360, 100)])
    f.save("img/flow.png")
"""
import html
import os
import pathlib
import shutil
import subprocess
import tempfile

PALETTE = {
    "navy": "#1f3864", "blue": "#2e75b6", "lblue": "#deeaf6", "green": "#2e7d32", "lgreen": "#e3f1e4",
    "orange": "#c55a11", "lorange": "#fbe5d6", "red": "#b02a2a", "lred": "#f8dede", "grey": "#7f7f7f",
    "lgrey": "#f2f2f2", "ink": "#1a1a1a", "white": "#ffffff",
}
NAVY, INK, WHITE = PALETTE["navy"], PALETTE["ink"], PALETTE["white"]


def find_browser():
    env = os.environ.get("BROWSER_BIN")
    if env:
        return env
    paths = [
        "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
        "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge",
        "/Applications/Chromium.app/Contents/MacOS/Chromium",
    ]
    for root in (os.environ.get("ProgramFiles"), os.environ.get("ProgramFiles(x86)")):
        if root:
            paths += [root + r"\Microsoft\Edge\Application\msedge.exe",
                      root + r"\Google\Chrome\Application\chrome.exe"]
    for p in paths:
        if os.path.exists(p):
            return p
    for name in ("google-chrome", "chromium", "chromium-browser", "microsoft-edge"):
        if shutil.which(name):
            return shutil.which(name)
    raise RuntimeError("No Chrome/Chromium/Edge found; set BROWSER_BIN")


class Fig:
    def __init__(self, width, height):
        self.w, self.h, self.items, self.colors = width, height, [], set()

    def rect(self, x, y, w, h, fill=WHITE, stroke=NAVY, r=8, sw=1.5, dash=False):
        d = ' stroke-dasharray="7 5"' if dash else ""
        self.items.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{fill}" '
                          f'stroke="{stroke}" stroke-width="{sw}"{d}/>')

    def text(self, x, y, t, size=18, fill=INK, anchor="middle", bold=False):
        self.items.append(f'<text x="{x}" y="{y}" font-size="{size}" fill="{fill}" text-anchor="{anchor}" '
                          f'font-weight="{700 if bold else 400}">{html.escape(t)}</text>')

    def box(self, x, y, w, h, lines, fill=WHITE, stroke=NAVY, size=17, color=INK, dash=False):
        """Rounded box with centred lines; the first line is bold, the rest 2px smaller."""
        self.rect(x, y, w, h, fill, stroke, dash=dash)
        step = size * 1.28
        first = y + h / 2 - step * (len(lines) - 1) / 2 + size * 0.35
        for i, t in enumerate(lines):
            self.text(x + w / 2, first + i * step, t, size if i == 0 else size - 2, color, bold=(i == 0))

    def zone(self, x, y, w, h, title, fill=PALETTE["lgrey"], stroke=PALETTE["grey"]):
        """Dashed area with a title in the top-left corner (network zone, site, department)."""
        self.rect(x, y, w, h, fill, stroke, 12, 1.5, True)
        self.text(x + 14, y + 24, title, 16, stroke, "start", True)

    def arrow(self, points, color=NAVY, sw=2.2, dash=False, both=False):
        self.colors.add(color)
        d = "M" + " L".join(f"{x},{y}" for x, y in points)
        da = ' stroke-dasharray="7 5"' if dash else ""
        start = f' marker-start="url(#s{color[1:]})"' if both else ""
        self.items.append(f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{sw}"{da} '
                          f'marker-end="url(#e{color[1:]})"{start}/>')

    def svg(self):
        marker = ('<marker id="{id}" viewBox="0 0 10 10" refX="{ref}" refY="5" markerWidth="8" markerHeight="8" '
                  'markerUnits="userSpaceOnUse" orient="auto"><path d="{d}" fill="{c}"/></marker>')
        marks = "".join(marker.format(id="e" + c[1:], ref=9, d="M0,0L10,5L0,10z", c=c)
                        + marker.format(id="s" + c[1:], ref=1, d="M10,0L0,5L10,10z", c=c)
                        for c in sorted(self.colors))
        return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{self.w}" height="{self.h}" '
                f'viewBox="0 0 {self.w} {self.h}" font-family="Arial, Helvetica, sans-serif"><defs>{marks}</defs>'
                f'<rect width="100%" height="100%" fill="#fff"/>{"".join(self.items)}</svg>')

    def save(self, png):
        png = pathlib.Path(png).resolve()
        png.parent.mkdir(parents=True, exist_ok=True)
        if png.exists():
            png.unlink()  # so a failed render cannot leave a stale picture behind
        with tempfile.TemporaryDirectory() as tmp:
            page = pathlib.Path(tmp) / "figure.html"
            page.write_text('<!doctype html><meta charset="utf-8"><style>html,body{margin:0;padding:0}'
                            'svg{display:block}</style>' + self.svg(), encoding="utf-8")
            subprocess.run([find_browser(), "--headless", "--disable-gpu", "--hide-scrollbars",
                            "--force-device-scale-factor=2", f"--window-size={self.w},{self.h}",
                            f"--screenshot={png}", page.as_uri()], check=True, capture_output=True)
        if not png.exists():
            raise RuntimeError(f"Browser produced no picture: {png}")
