import sys
import time

from PySide6.QtWidgets import QApplication
from PySide6.QtGui import QGuiApplication  # noqa: F401

app = QApplication(sys.argv)

from app.chart import DRAW_LIMIT, ChartTab, History  # noqa: E402

h = History()
c = ChartTab(h)
c.resize(900, 500)
c.show()
c.add_variable(1, "много", "")

n = DRAW_LIMIT * 3
now = time.time()
for i in range(n):
    h.append(1, now + i * 0.01, float(i % 100))

step = 1 + n // DRAW_LIMIT
print("точек в истории :", n)
print("шаг прореживания:", step)
print("ожидаем передать:", len(h.times[1][::step]))

c._mark_dirty()
c._redraw()
app.processEvents()

xs = c._curves[1].getData()[0]
print("реально на кривой:", len(xs))
print()
print("первая точка истории :", round(h.times[1][0] - now, 4))
print("первая точка кривой  :", round(xs[0] - now, 4))
print("последняя в истории  :", round(h.times[1][-1] - now, 4))
print("последняя на кривой  :", round(xs[-1] - now, 4))

# clipToView отсекает то, что вне видимой области — вот причина расхождения
print()
lo, hi = c.plot.getViewBox().viewRange()[0]
print("видимый диапазон     :", round(lo - now, 1), "..", round(hi - now, 1))
print("период поля          :", c.window_spin.value(), "с")
print("вся запись занимает  :", round(h.times[1][-1] - h.times[1][0], 1), "с")

c.plot.setClipToView(False)
c._mark_dirty()
c._redraw()
app.processEvents()
xs2 = c._curves[1].getData()[0]
print()
print("без clipToView на кривой:", len(xs2))
print("первая точка            :", round(xs2[0] - now, 4))
print("совпала с историей      :", abs(xs2[0] - h.times[1][0]) < 0.001)
