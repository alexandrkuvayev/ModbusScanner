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

t0 = time.time() - 60
for i in range(61):
    h.append(1, t0 + i, float(i))
c._mark_dirty()
c._redraw()
print("до очистки      : range =", [round(v - t0, 1) for v in vb.viewRange()[0]])
print("                  _last_set_x =",
      None if c._last_set_x is None else [round(v - t0, 1) for v in c._last_set_x])

c.clear_history()
print()
print("clear_history вызван, _dirty =", c._dirty)
c._redraw()
print("после _redraw   : _dirty =", c._dirty)
print("                  history пуста:", not h.times)
print("                  range =", [round(v - t0, 1) for v in vb.viewRange()[0]])
print("                  _last_set_x =",
      None if c._last_set_x is None else [round(v - t0, 1) for v in c._last_set_x])
print("                  автодиапазон Y включён:", vb.autoRangeEnabled())

# новые данные
now = time.time()
for i in range(20):
    h.append(1, now + i, 500.0 + i)
print()
print("добавлено 20 точек напрямую в history")
print("earliest/latest :", round(h.earliest() - t0, 1), "/", round(h.latest() - t0, 1))

c._mark_dirty()
c._redraw()
print()
print("после _redraw   : range =", [round(v - t0, 1) for v in vb.viewRange()[0]])
print("                  ожидалось примерно:",
      [round(h.latest() - 60 - t0, 1), round(h.latest() - t0, 1)])
xs = c._curves[1].getData()[0]
print("                  точек на кривой (после clipToView):",
      0 if xs is None else len(xs))
print("                  live =", c.live_check.isChecked(),
      "| _manual_x =", c._manual_x)

# та же проверка, но без clipToView — чтобы понять, дело в отсечении или в данных
c.plot.setClipToView(False)
c._mark_dirty()
c._redraw()
xs2 = c._curves[1].getData()[0]
print()
print("без clipToView  : точек на кривой =", 0 if xs2 is None else len(xs2))
print("                  range =", [round(v - t0, 1) for v in vb.viewRange()[0]])
