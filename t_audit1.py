import sys

from PySide6.QtWidgets import QApplication
from PySide6.QtGui import QGuiApplication  # noqa: F401

app = QApplication(sys.argv)

from app.main_window import build_write, parse_number  # noqa: E402
from app.models import ByteOrder, ConnectionSettings, Variable, Wide32Format  # noqa: E402

print("=== 1. знак у отрицательных HEX/BIN ===")
for text, want in (("-0x10", -16.0), ("-0x1F", -31.0), ("-0b101", -5.0),
                   ("0x10", 16.0), ("0b101", 5.0)):
    try:
        got = parse_number(text)
    except Exception as exc:
        got = f"{type(exc).__name__}: {exc}"
    mark = "ok " if got == want else "БАГ"
    print(f"  {mark} parse_number({text!r:>9}) = {got!r:>8}   ждали {want}")

print()
print("=== 2. inf / nan в 16-битную запись ===")
v16 = Variable(slave=1, func_code=0x06, address=1)
for text in ("inf", "-inf", "nan", "infinity", "1e999"):
    try:
        cmd = build_write(v16, text)
        res = f"прошло: {cmd.words}"
    except ValueError as exc:
        res = f"ValueError (обработается): {exc}"
    except Exception as exc:
        res = f"НЕ ПЕРЕХВАТИТСЯ: {type(exc).__name__}: {exc}"
    print(f"  {text!r:>10} -> {res}")

print()
print("=== 3. выход за диапазон 32-битной записи ===")
for wide, text in ((Wide32Format.INT32, "5000000000"),
                   (Wide32Format.INT32, "-5000000000"),
                   (Wide32Format.UINT32, "9999999999"),
                   (Wide32Format.FLOAT32, "1e39"),
                   (Wide32Format.FLOAT32, "inf")):
    v = Variable(slave=1, func_code=0x10, address=1)
    v.wide = wide
    v.byte_order = ByteOrder.BIG
    try:
        cmd = build_write(v, text)
        res = f"прошло: {cmd.words}"
    except ValueError as exc:
        res = f"ValueError (обработается): {exc}"
    except Exception as exc:
        res = f"НЕ ПЕРЕХВАТИТСЯ: {type(exc).__name__}: {exc}"
    print(f"  {wide.value:>8} {text!r:>14} -> {res}")

print()
print("=== 4. summary() при пустой/битой четности ===")
for parity in ("", None, 123, "N"):
    s = ConnectionSettings(port="COM1", parity=parity)
    try:
        res = s.summary()
    except Exception as exc:
        res = f"ПАДЕНИЕ: {type(exc).__name__}: {exc}"
    print(f"  parity={parity!r:>6} -> {res}")

print()
print("=== 5. from_dict без валидации типов ===")
s = ConnectionSettings.from_dict({"timeout_ms": "abc", "baudrate": "fast", "parity": ""})
print(f"  timeout_ms = {s.timeout_ms!r}  (тип {type(s.timeout_ms).__name__})")
print(f"  baudrate   = {s.baudrate!r}")
print(f"  parity     = {s.parity!r}")
try:
    print("  timeout_ms * 4 =", s.timeout_ms * 4, "<- closeEvent так считает таймаут")
except Exception as exc:
    print(f"  closeEvent упадёт: {type(exc).__name__}: {exc}")
try:
    max(s.timeout_ms, 1) / 1000.0
    print("  worker: пересчёт таймаута прошёл")
except Exception as exc:
    print(f"  worker упадёт: {type(exc).__name__}: {exc}")
