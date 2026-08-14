import sys
import time

from PySide6.QtWidgets import QApplication
from PySide6.QtGui import QGuiApplication  # noqa: F401

app = QApplication(sys.argv)

from app.chart import DEFAULT_MAX_POINTS, DRAW_LIMIT, ChartTab, History  # noqa: E402

fails = []


def check(label, got, want):
    ok = got == want
    if not ok:
        fails.append(label)
    print(f"  {'ok ' if ok else 'FAIL'} {label}: {got}" + ("" if ok else f" (ждали {want})"))


def new_chart(n_points=42):
    h = History()
    c = ChartTab(h)
    c.resize(900, 500)
    c.show()
    c.add_variable(1, "Ток", "")
    now = time.time()
    for i in range(n_points):
        h.append(1, now - n_points + i, float(i))
    c._mark_dirty()
    c._redraw()
    return h, c


def pts(c, uid=1):
    xs = c._curves[uid].getData()[0]
    return 0 if xs is None else len(xs)


print("=== 1. линия видна при любом периоде (был главный дефект) ===")
h, c = new_chart()
for window in (60, 3600, 24371, 86400):
    c.window_spin.setValue(window)
    c._redraw()
    app.processEvents()
    check(f"период {window} с", pts(c) > 0, True)

print()
print("=== 2. зум колесом не портит поле «Период» ===")
h, c = new_chart()
c.window_spin.setValue(60)
c._release_manual()
c._mark_dirty()
c._redraw()
vb = c.plot.getViewBox()
for _ in range(6):
    vb.scaleBy((4.0, 1.0))
    vb.sigRangeChangedManually.emit(vb.state["mouseEnabled"])
    app.processEvents()
check("поле «Период» осталось 60", c.window_spin.value(), 60)
check("флаг ручного масштаба", c._manual_x, True)
check("подпись «ручной масштаб» видна", c.manual_label.isVisible(), True)
check("точки на кривой есть", pts(c) > 0, True)

print()
print("=== 3. «Сбросить масштаб» возвращает автоматику ===")
c.reset_zoom()
app.processEvents()
check("флаг снят", c._manual_x, False)
check("подпись скрыта", c.manual_label.isVisible(), False)

print()
print("=== 4. кнопка «Очистить» ===")
h, c = new_chart()
before = pts(c)
c.clear_btn.click()
app.processEvents()
c._redraw()
check("история пуста", h.times, {})
check("кривые остались", len(c.plotted_uids()), 1)
check("кривая обнулена", pts(c), 0)
check("автопрокрутка включена", c.live_check.isChecked(), True)
check("ручной масштаб сброшен", c._manual_x, False)

# после очистки приходят новые данные
now = time.time()
for i in range(30):
    h.append(1, now + i * 0.1, 500.0 + i)
c.note_values([(1, 500.0)], 100000)
c._redraw()
app.processEvents()
n = pts(c)
lo, hi = c.plot.getViewBox().viewRange()[0]
xs = c._curves[1].getData()[0]
visible = sum(1 for x in xs if lo <= x <= hi) if xs is not None else 0
check("линия вернулась", n > 0, True)
check("точки в видимой области", visible > 0, True)

print()
print("=== 5. очистка при ручном масштабе (был бы застрявший диапазон) ===")
h, c = new_chart()
vb = c.plot.getViewBox()
vb.scaleBy((8.0, 1.0))
vb.sigRangeChangedManually.emit(vb.state["mouseEnabled"])
app.processEvents()
check("ручной режим включён", c._manual_x, True)
c.clear_history()
c._redraw()
now = time.time()
for i in range(20):
    h.append(1, now + i * 0.1, 7.0)
c.note_values([(1, 7.0)], 100000)
c._redraw()
app.processEvents()
xs = c._curves[1].getData()[0]
lo, hi = vb.viewRange()[0]
visible = sum(1 for x in xs if lo <= x <= hi) if xs is not None else 0
check("после очистки данные видны", visible > 0, True)

print()
print("=== 6. ограничение истории по числу точек ===")
h = History()
for i in range(1000):
    h.append(1, float(i), float(i))
    h.append(2, float(i), float(i))
h.trim(100)
check("uid 1 обрезан до 100", len(h.times[1]), 100)
check("uid 2 обрезан до 100", len(h.times[2]), 100)
check("осталась последняя точка", h.times[1][-1], 999.0)
check("самая старая отброшена", h.times[1][0], 900.0)
check("значения синхронны времени", len(h.values[1]), 100)
check("total_points", h.total_points(), 200)

h2 = History()
for i in range(50):
    h2.append(1, float(i), float(i))
h2.trim(100)
check("меньше предела — не тронуто", len(h2.times[1]), 50)
h2.trim(0)
check("нулевой предел игнорируется", len(h2.times[1]), 50)

print()
print("=== 7. ограничение не зависит от времени между точками ===")
h3 = History()
# редкие точки: раз в час
for i in range(300):
    h3.append(1, i * 3600.0, float(i))
h3.trim(200)
span_h = (h3.times[1][-1] - h3.times[1][0]) / 3600
check("200 точек сохранено", len(h3.times[1]), 200)
check(f"покрыто {span_h:.0f} ч (время не ограничивает)", span_h > 24, True)

print()
print("=== 8. прореживание при отрисовке ===")
h4 = History()
c4 = ChartTab(h4)
c4.resize(900, 500)
c4.show()
c4.add_variable(1, "много", "")
n_big = DRAW_LIMIT * 3
now = time.time()
for i in range(n_big):
    h4.append(1, now + i * 0.01, float(i % 100))
c4._mark_dirty()
c4._redraw()
drawn = pts(c4)
print(f"  точек в истории: {n_big}, отрисовано: {drawn}")
check("прорежено", drawn < n_big, True)
check("линия не исчезла", drawn > 1000, True)
# clipToView отдаёт только видимую часть, поэтому проверяем прореживание
# на полных данных, отключив отсечение
c4.plot.setClipToView(False)
c4._mark_dirty()
c4._redraw()
app.processEvents()
xs_full = c4._curves[1].getData()[0]
expected = len(h4.times[1][:: 1 + n_big // DRAW_LIMIT])
check("шаг прореживания верный", len(xs_full), expected)
check("первая точка сохранена", abs(xs_full[0] - h4.times[1][0]) < 0.001, True)
check("последняя точка близко к концу",
      abs(xs_full[-1] - h4.times[1][-1]) < 0.1, True)
c4.plot.setClipToView(True)

print()
print("=== 9. значение по умолчанию ===")
h5 = History()
c5 = ChartTab(h5)
c5.add_variable(1, "x", "")
for i in range(DEFAULT_MAX_POINTS + 500):
    h5.append(1, float(i), 1.0)
c5.note_values([(1, 1.0)], 0)   # 0 -> берётся DEFAULT_MAX_POINTS
check("предел по умолчанию применён", len(h5.times[1]) <= DEFAULT_MAX_POINTS, True)

print()
print("ПРОВАЛОВ:", len(fails))
for f in fails:
    print("   -", f)
print("CHART OK" if not fails else "ЕСТЬ ПРОБЛЕМЫ")
