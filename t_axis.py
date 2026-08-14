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

# 300 секунд записи, значение == номер секунды
t0 = time.time() - 300
c.add_variable(1, "test", "")
for i in range(301):
    h.append(1, t0 + i, float(i))

c.window_spin.setValue(30)
c.live_check.setChecked(True)
c._mark_dirty()
c._redraw()


def xr():
    left, right = vb.viewRange()[0]
    return round(left - t0, 1), round(right - t0, 1)


def manual_zoom(left_off, right_off):
    """Достоверная имитация действия мышью: pyqtgraph меняет диапазон,
    затем испускает sigRangeChangedManually."""
    vb.setXRange(t0 + left_off, t0 + right_off, padding=0)
    vb.sigRangeChangedManually.emit(vb.state["mouseEnabled"])
    app.processEvents()


print("[1] исходное окно, автопрокрутка :", xr(), "| live =", c.live_check.isChecked())

# --- главный дефект: ручной зум должен удержаться при поступлении данных ---
manual_zoom(0, 30)
print("[2] после ручного зума в начало  :", xr())
print("    флаг _manual_x               :", c._manual_x)
print("    live снялась сама            :", not c.live_check.isChecked())

# приходят новые точки — раньше вид уезжал обратно
for k in range(5):
    h.append(1, time.time() + k, 999.0 + k)
c.note_values([(1, 999.0)], 3600)
c._redraw()
print("[3] после новых точек и перерисовки:", xr())
print("    вид удержался                :", xr() == (0.0, 30.0))

# данные всё равно дорисовываются
xs, ys = c._curves[1].getData()
print("    точек на кривой              :", len(xs), "(растёт, значит рисуется)")

# --- поле «Период» показывает фактическую ширину ---
manual_zoom(100, 145)
print()
print("[4] зум на 45 с                  :", xr())
print("    поле «Период»                :", c.window_spin.value(), "с")
print("    совпало с шириной            :", c.window_spin.value() == 45)

# --- нет петли: повторные перерисовки не двигают вид ---
before = xr()
for _ in range(5):
    c._mark_dirty()
    c._redraw()
print("[5] 5 перерисовок подряд         :", xr(), "| стабильно:", xr() == before)

# --- возврат управления: кнопка «Сбросить масштаб» ---
c.reset_zoom()
print()
print("[6] после «Сбросить масштаб»     :", xr(), "| _manual_x =", c._manual_x)

# --- возврат управления: смена периода ---
manual_zoom(0, 30)
print("[7] снова ручной зум             :", c._manual_x)
c.window_spin.setValue(60)
c._redraw()
print("    после смены периода          :", xr(), "| _manual_x =", c._manual_x)

# --- возврат управления: перемотка ---
manual_zoom(0, 20)
c.scroll.setValue(500)
c._redraw()
print("[8] после перемотки              :", xr(), "| _manual_x =", c._manual_x)

# --- возврат управления: включили «Реальное время» ---
manual_zoom(0, 20)
c.live_check.setChecked(True)
c._redraw()
right_now = vb.viewRange()[0][1]
print("[9] после включения live         :", "_manual_x =", c._manual_x,
      "| правый край у последней точки:", abs(right_now - h.latest()) < 0.01)

# --- каверзный случай: изменение ТОЛЬКО по вертикали ---
c.reset_zoom()
c.live_check.setChecked(True)
c._mark_dirty()
c._redraw()
x_before = xr()
manual_before = c._manual_x
# двигаем только Y и испускаем тот же сигнал
vb.setYRange(-500, 500, padding=0)
vb.sigRangeChangedManually.emit(vb.state["mouseEnabled"])
app.processEvents()
print()
print("[10] изменение только по Y:")
print("     ось X не двигалась          :", xr() == x_before)
print("     _manual_x остался ложным    :", c._manual_x is False,
      f"(было {manual_before})")
print("     live не снялась             :", c.live_check.isChecked())

# --- ручной масштаб по Y сохраняется при потоке данных ---
vb.setYRange(-100, 100, padding=0)
vb.sigRangeChangedManually.emit(vb.state["mouseEnabled"])
y_before = [round(v, 1) for v in vb.viewRange()[1]]
for k in range(3):
    h.append(1, time.time() + 10 + k, 5000.0)
c.note_values([(1, 5000.0)], 3600)
c._redraw()
y_after = [round(v, 1) for v in vb.viewRange()[1]]
print("[11] ручной масштаб Y при потоке :", y_before, "->", y_after,
      "| сохранён:", y_before == y_after)

print("AXIS OK")
