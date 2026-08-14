import os
import sys
import time
import types

os.environ["QT_QPA_PLATFORM"] = "offscreen"

from PySide6.QtWidgets import QApplication
from PySide6.QtGui import QGuiApplication  # noqa: F401
from PySide6.QtCore import QTimer


class Resp:
    def __init__(s, regs=None, bits=None, exc=None):
        s.registers = regs or []
        s.bits = bits or []
        s.exception_code = exc

    def isError(s):
        return s.exception_code is not None


class Fake:
    def __init__(s, **k):
        pass

    def connect(s):
        return True

    def close(s):
        pass

    def read_holding_registers(s, a, count=1, device_id=1):
        time.sleep(0.01)
        return Resp(regs=[100 + a + i for i in range(count)])

    def read_input_registers(s, a, count=1, device_id=1):
        return Resp(exc=2)

    def read_coils(s, a, count=1, device_id=1):
        return Resp(bits=[True] * count)

    def read_discrete_inputs(s, a, count=1, device_id=1):
        return Resp(bits=[False] * count)

    def write_register(s, a, v, device_id=1):
        return Resp(regs=[v])

    def write_registers(s, a, v, device_id=1):
        return Resp()

    def write_coil(s, a, v, device_id=1):
        return Resp()

    def write_coils(s, a, v, device_id=1):
        return Resp()


sys.modules["pymodbus.client"] = types.SimpleNamespace(ModbusSerialClient=Fake)

app = QApplication(sys.argv)

from app.main_window import MainWindow  # noqa: E402
from app.models import Variable  # noqa: E402

w = MainWindow()
w.show()
w.settings.port = "COM50"
w.settings.poll_delay_ms = 10
w.settings.timeout_ms = 50

v = Variable(slave=1, func_code=0x03, address=10, name="Ток")
w.model.set_variables([v])
w.add_to_chart([v])
ch = w.chart
vb = ch.plot.getViewBox()


def pts():
    xs = ch._curves[v.uid].getData()[0]
    return 0 if xs is None else len(xs)


def visible_pts():
    xs = ch._curves[v.uid].getData()[0]
    if xs is None or not len(xs):
        return 0
    lo, hi = vb.viewRange()[0]
    return sum(1 for x in xs if lo <= x <= hi)


st = {}


def phase_before():
    st["hist_before"] = len(w.history.times.get(v.uid, []))
    st["pts_before"] = pts()
    st["vis_before"] = visible_pts()


def phase_clear():
    ch.clear_btn.click()          # именно кнопка «Очистить», как у пользователя
    app.processEvents()
    ch._redraw()
    st["hist_after_clear"] = len(w.history.times.get(v.uid, []))
    st["pts_after_clear"] = pts()
    st["curves_after_clear"] = len(ch.plotted_uids())
    st["range_after_clear"] = list(vb.viewRange()[0])


def phase_after():
    st["hist_after"] = len(w.history.times.get(v.uid, []))
    st["pts_after"] = pts()
    st["vis_after"] = visible_pts()
    st["range_after"] = list(vb.viewRange()[0])
    st["latest"] = w.history.latest()
    w.stop_polling()


w.start_polling()
QTimer.singleShot(900, phase_before)
QTimer.singleShot(1000, phase_clear)
QTimer.singleShot(2000, phase_after)
QTimer.singleShot(2600, app.quit)
QTimer.singleShot(9000, app.quit)
app.exec()
w.stop_polling()

print("=== до нажатия «Очистить» ===")
print("  точек в истории       :", st.get("hist_before"))
print("  точек на кривой       :", st.get("pts_before"))
print("  из них в видимой части:", st.get("vis_before"))

print()
print("=== сразу после «Очистить» ===")
print("  точек в истории       :", st.get("hist_after_clear"))
print("  точек на кривой       :", st.get("pts_after_clear"))
print("  кривых на графике     :", st.get("curves_after_clear"))

print()
print("=== через 1 с опроса после очистки ===")
print("  точек в истории       :", st.get("hist_after"))
print("  точек на кривой       :", st.get("pts_after"))
print("  из них в видимой части:", st.get("vis_after"))

rng_c = st.get("range_after_clear")
rng_a = st.get("range_after")
latest = st.get("latest")
if rng_c and rng_a and latest:
    print()
    print("  диапазон после очистки:", [round(x - latest, 1) for x in rng_c], "(отн. последней точки)")
    print("  диапазон в конце      :", [round(x - latest, 1) for x in rng_a])
    print("  правый край догнал данные:", abs(rng_a[1] - latest) < 1.0)

ok = (st.get("pts_after", 0) > 0) and (st.get("vis_after", 0) > 0)
print()
print("ЛИНИИ ВЕРНУЛИСЬ:" , ok)
