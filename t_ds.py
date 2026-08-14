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
c.add_variable(1, "Ток", "")

now = time.time()
for i in range(42):
    h.append(1, now - 42 + i, float(i))


def pts():
    xs = c._curves[1].getData()[0]
    return 0 if xs is None else len(xs)


print("42 точки данных, окно меняем:")
for window in (60, 300, 3600, 24371, 86400):
    c.window_spin.blockSignals(True)
    c.window_spin.setValue(window)
    c.window_spin.blockSignals(False)
    c._release_manual()
    c._mark_dirty()
    c._redraw()
    app.processEvents()
    print(f"   период {window:>6} с -> точек на кривой: {pts()}")

print()
print("тот же случай без auto-downsampling:")
c.plot.setDownsampling(auto=False)
for window in (60, 24371, 86400):
    c.window_spin.blockSignals(True)
    c.window_spin.setValue(window)
    c.window_spin.blockSignals(False)
    c._release_manual()
    c._mark_dirty()
    c._redraw()
    app.processEvents()
    print(f"   период {window:>6} с -> точек на кривой: {pts()}")

print()
print("и без clipToView:")
c.plot.setClipToView(False)
for window in (60, 24371):
    c.window_spin.blockSignals(True)
    c.window_spin.setValue(window)
    c.window_spin.blockSignals(False)
    c._release_manual()
    c._mark_dirty()
    c._redraw()
    app.processEvents()
    print(f"   период {window:>6} с -> точек на кривой: {pts()}")
