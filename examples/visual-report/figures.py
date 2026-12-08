"""Figures for the sample report. All product names and numbers are made up."""
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "scripts"))
from svgfig import Fig, PALETTE as C  # noqa: E402

out = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else HERE / "img"

f = Fig(1000, 190)
for i, name in enumerate(["Phần mềm A", "Phần mềm B", "Phần mềm C"]):
    ok = i == 0
    f.box(20, 10 + i * 62, 220, 48, [name], C["lblue"] if ok else C["lgrey"], C["blue"] if ok else C["grey"])
f.arrow([(240, 34), (578, 34)], C["green"])
f.box(580, 10, 400, 48, ["Phần mềm A: đề xuất"], C["lgreen"], C["green"])
f.save(out / "summary.png")

f = Fig(1000, 330)
f.zone(20, 10, 960, 100, "INTERNET", "#fdf6f0", C["orange"])
f.box(350, 40, 300, 56, ["Người dùng", "trình duyệt web"], stroke=C["orange"])
f.box(350, 140, 300, 48, ["WAF"], C["lorange"], C["orange"])
f.zone(20, 215, 960, 105, "MẠNG NỘI BỘ", "#f2f8f2", C["green"])
f.box(350, 245, 300, 60, ["Máy chủ ứng dụng", "và cơ sở dữ liệu"], stroke=C["green"])
f.arrow([(500, 96), (500, 138)], C["orange"])
f.arrow([(500, 188), (500, 243)], C["orange"])
f.save(out / "arch.png")
print("figures ->", out)
