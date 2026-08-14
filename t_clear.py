import sys
import time

from PySide6.QtWidgets import QApplication
from PySide6.QtGui import QGuiApplication  # noqa: F401

app = QApplication(sys.argv)

from app.chart import ChartTab, History  # noqa: E402

h = History()
c = ChartTab(h)
c.resize(900, 500)
c.show()
vb = c.plot.getViewBox()

c.add_variable(1, "Ток", "")
c.add_variable(2, "Напряжение", "")

t0 = time.time() - 60
for i in range(61):
    h.append(1, t0 + i, float(i))
    h.append(2, t0 + i, 100.0 - i)
c._mark_dirty()
c._redraw()

print("=== до нажатия «Очистить» ===")
print("кривых            :", len(c.plotted_uids()))
print("точек в истории   :", {k: len(v) for k, v in h.times.items()})
print("точек на кривой 1 :", len(c._curves[1].getData()[0]))
print("диапазон X        :", [round(v - t0, 1) for v in vb.viewRange()[0]])

c.clear_history()
c._redraw()

print()
def n_pts(uid):
    xs = c._curves[uid].getData()[0]
    return 0 if xs is None else len(xs)

print("=== сразу после «Очистить» ===")
print("кривых            :", len(c.plotted_uids()), "(должно остаться 2)")
print("точек в истории   :", {k: len(v) for k, v in h.times.items()})
print("точек на кривой 1 :", n_pts(1))
print("галочки в списке  :", [
    c.legend.item(i).checkState().name for i in range(c.legend.count())
])
print("кривые видимы     :", [c._curves[u].isVisible() for u in c.plotted_uids()])
print("_manual_x         :", c._manual_x)
print("live              :", c.live_check.isChecked())
print("диапазон X        :", [round(v, 1) for v in vb.viewRange()[0]])

# приходят новые данные — линии должны появиться снова
print()
print("=== новые значения после очистки ===")
now = time.time()
for i in range(20):
    h.append(1, now + i, 500.0 + i)
    h.append(2, now + i, 700.0 - i)
c.note_values([(1, 500.0), (2, 700.0)], 3600)
c._redraw()

xs1, ys1 = c._curves[1].getData()
xs1 = xs1 if xs1 is not None else []
print("точек в истории   :", {k: len(v) for k, v in h.times.items()})
print("точек на кривой 1 :", 0 if xs1 is None else len(xs1))
print("кривые видимы     :", [c._curves[u].isVisible() for u in c.plotted_uids()])
rng = vb.viewRange()[0]
print("диапазон X        :", [round(v, 1) for v in rng])

# попадают ли данные в видимую область
if len(xs1):
    inside = sum(1 for x in xs1 if rng[0] <= x <= rng[1])
    print("точек в видимой области:", inside, "из", len(xs1))
    print("данные видны на экране :", inside > 0)
else:
    print("ЛИНИЙ НЕТ: кривая пуста")
