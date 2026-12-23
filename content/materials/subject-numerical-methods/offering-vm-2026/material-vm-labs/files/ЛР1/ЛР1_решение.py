import math
import sys
from decimal import Decimal, ROUND_CEILING, ROUND_FLOOR, ROUND_HALF_UP

REPORT = "Отчет_ЛР1.txt"


def D(x):
    return Decimal(str(x))


def q(x, places, mode=ROUND_HALF_UP):
    return float(D(x).quantize(Decimal(1).scaleb(-places), rounding=mode))


def ceil_sig(x, sig=1):
    x = abs(float(x))
    if x == 0:
        return 0.0
    e = math.floor(math.log10(x)) - sig + 1
    return math.ceil(round(x / 10 ** e, 9)) * 10.0 ** e


def ru(x, nd=8):
    s = f"{float(x):.{nd}f}".rstrip("0").rstrip(".")
    return s.replace(".", ",") if s not in ("", "-0") else "0"


def task1(L):
    A = L.append
    X, X1 = 0.12138, 0.121
    dX1 = abs(X - X1)
    Dp = ceil_sig(dX1)
    drel = Dp / X1
    drel_p = ceil_sig(drel)
    narrow = Dp <= 0.5 * 10 ** -3
    wide = Dp <= 10 ** -3

    A("")
    A("=" * 50)
    A("ЗАДАЧА 1.  X = 0,12138 (все цифры верны в узком смысле)")
    A("=" * 50)
    A("")
    A("Округление до трёх значащих цифр: X1 = 0,121.")
    A("")
    A(f"Δ(X1) = |X − X1| = |0,12138 − 0,121| = {ru(dX1)}")
    A(f"Предельная абсолютная погрешность (с избытком до 1 значащей цифры):")
    A(f"  Δ = {ru(Dp)}")
    A(f"Предельная относительная погрешность:")
    A(f"  δ = Δ / X1 = {ru(Dp)} / 0,121 = {ru(drel, 4)} → с избытком δ = {ru(drel_p)} = {ru(drel_p * 100, 1)} %")
    A("")
    A(f"Верные цифры числа X1 = 0,121:")
    A(f"  узкий смысл:   Δ = {ru(Dp)} ≤ 0,0005 → цифры 1, 2, 1 верны: {('да' if narrow else 'нет')}")
    A(f"  широкий смысл: Δ = {ru(Dp)} ≤ 0,001  → цифры 1, 2, 1 верны: {('да' if wide else 'нет')}")
    A("")
    A("Вывод: все три значащие цифры числа X1 = 0,121 верны и в узком, и в широком смысле.")
    A("")


def task2(L):
    A = L.append
    a, b, c = 0.9319, 15.347, 0.409
    da, db, dc = 0.00005, 0.0005, 0.0005
    z_true = math.log(b - a) / (a * a + 12 * c)

    A("")
    A("=" * 50)
    A("ЗАДАЧА 2.  Z = ln(b − a) / (a² + 12c),  a = 0,9319; b = 15,347; c = 0,409")
    A("=" * 50)
    A("")
    A("У всех исходных данных все цифры верны в узком смысле:")
    A(f"Δa = {ru(da)},  Δb = {ru(db)},  Δc = {ru(dc)}")
    A(f"Контрольное значение (вычислено точно): Z = {ru(z_true, 5)}")
    A("")

    A("-" * 50)
    A("СПОСОБ 1. Правила подсчёта цифр")
    A("-" * 50)
    m1_bma = q(b - a, 4)
    m1_ln = q(math.log(m1_bma), 4)
    m1_a2 = q(a * a, 5)
    m1_12c = q(12 * c, 2)
    m1_den = q(m1_a2 + m1_12c, 3)
    m1_Z = q(m1_ln / m1_den, 4)
    m1_ans = q(m1_Z, 3)
    A(f"1) b − a = 15,347 − 0,9319 = {ru(b - a)} ≈ {ru(m1_bma)}")
    A("   (правило сложения: 3 десятичных знака, как в b, + одна запасная)")
    A(f"2) ln(b − a) = ln {ru(m1_bma)} = {ru(math.log(m1_bma))} ≈ {ru(m1_ln)}")
    A("   (|1/x| = 0,07 < 1 → десятичных знаков столько же, + запасная)")
    A(f"3) a² = 0,9319² = {ru(a * a)} ≈ {ru(m1_a2)}")
    A("   (правило умножения: 4 значащие цифры + запасная)")
    A(f"4) 12c = 12 · 0,409 = {ru(12 * c)} ≈ {ru(m1_12c)}")
    A("   (|12| ≤ 10² → на 2 десятичных знака меньше, чем в c, + запасная)")
    A(f"5) a² + 12c = {ru(m1_a2)} + {ru(m1_12c)} = {ru(m1_a2 + m1_12c)} ≈ {ru(m1_den)}")
    A("   (правило сложения: 2 десятичных знака + запасная)")
    A(f"6) Z = {ru(m1_ln)} / {ru(m1_den)} = {ru(m1_ln / m1_den)} ≈ {ru(m1_Z)}")
    A("   (правило деления: 3 значащие цифры + запасная)")
    A(f"Округляем без запасной цифры:  Z ≈ {ru(m1_ans)}")
    A("")

    A("-" * 50)
    A("СПОСОБ 2. Метод учёта границ абсолютных погрешностей")
    A("-" * 50)
    A("(погрешности округляем с избытком до одной значащей цифры)")
    v1 = b - a
    d1 = ceil_sig(db + da)
    v1r = q(v1, 4)
    A(f"1) b − a = {ru(v1)}")
    A(f"   Δ(b−a) = Δb + Δa = {ru(db)} + {ru(da)} = {ru(db + da)} ≤ {ru(d1)}")
    A(f"   {ru(d1)} ≤ 0,005 → 3 верных десятичных знака, с запасной: {ru(v1r)}")
    v2 = math.log(v1r)
    d2 = ceil_sig((db + da) / v1)
    v2r = q(v2, 5)
    A(f"2) ln(b − a) = ln {ru(v1r)} = {ru(v2)}")
    A(f"   Δ(ln) = Δ(b−a)/(b−a) = {ru(db + da)}/{ru(v1)} = {ru((db + da) / v1)} ≤ {ru(d2)}")
    A(f"   {ru(d2)} ≤ 0,00005 → 4 верных десятичных знака, с запасной: {ru(v2r)}")
    v3 = a * a
    d3 = ceil_sig(2 * a * da)
    v3r = q(v3, 4)
    A(f"3) a² = {ru(v3)}")
    A(f"   Δ(a²) = 2a·Δa = 2 · 0,9319 · {ru(da)} = {ru(2 * a * da)} ≤ {ru(d3)}")
    A(f"   {ru(d3)} ≤ 0,0005 → 3 верных десятичных знака, с запасной: {ru(v3r)}")
    v4 = 12 * c
    d4 = ceil_sig(12 * dc)
    v4r = q(v4, 2)
    A(f"4) 12c = {ru(v4)}")
    A(f"   Δ(12c) = 12·Δc = {ru(12 * dc)}")
    A(f"   {ru(d4)} ≤ 0,05 → 1 верный десятичный знак, с запасной: {ru(v4r)}")
    v5 = v3r + v4r
    d5 = ceil_sig(d3 + d4)
    v5r = q(v5, 2)
    A(f"5) a² + 12c = {ru(v3r)} + {ru(v4r)} = {ru(v5)}")
    A(f"   Δ = Δ(a²) + Δ(12c) = {ru(d3)} + {ru(d4)} = {ru(d3 + d4)} ≤ {ru(d5)}")
    A(f"   {ru(d5)} ≤ 0,05 → 1 верный десятичный знак, с запасной: {ru(v5r)}")
    v6 = v2r / v5r
    d6_raw = d2 / v5r + v2r * d5 / v5r ** 2
    d6 = ceil_sig(d6_raw)
    A(f"6) Z = {ru(v2r)} / {ru(v5r)} = {ru(v6)}")
    A(f"   ΔZ = Δ(ln)/den + ln·Δ(den)/den² = {ru(d2)}/{ru(v5r)} + {ru(v2r)}·{ru(d5)}/{ru(v5r)}² = {ru(d6_raw, 5)} ≤ {ru(d6)}")
    A(f"   {ru(d6)} ≤ 0,001 → верны сотые (узкий смысл), округляем до тысячных (широкий смысл):")
    A(f"   Z = {ru(q(v6, 3))} ± 0,001")
    A("")

    A("-" * 50)
    A("СПОСОБ 3. Способ границ")
    A("-" * 50)
    nga, vga = q(a - da, 5), q(a + da, 5)
    ngb, vgb = q(b - db, 4), q(b + db, 4)
    ngc, vgc = q(c - dc, 4), q(c + dc, 4)
    A("Границы исходных данных (цифры верны в узком смысле):")
    A(f"  {ru(nga)} < a < {ru(vga)};   {ru(ngb)} < b < {ru(vgb)};   {ru(ngc)} < c < {ru(vgc)}")
    A("Z возрастает по b и убывает по a и c, поэтому:")
    A("  НГZ = ln(НГb − ВГa) / (ВГa² + 12·ВГc)")
    A("  ВГZ = ln(ВГb − НГa) / (НГa² + 12·НГc)")
    A("(НГ округляются по недостатку, ВГ — по избытку)")
    ng_bma = q(float(D(ngb) - D(vga)), 5, ROUND_FLOOR)
    vg_bma = q(float(D(vgb) - D(nga)), 5, ROUND_CEILING)
    A(f"1) НГ(b−a) = {ru(ngb)} − {ru(vga)} = {ru(float(D(ngb) - D(vga)))} ≈ {ru(ng_bma)}")
    A(f"   ВГ(b−a) = {ru(vgb)} − {ru(nga)} = {ru(float(D(vgb) - D(nga)))} ≈ {ru(vg_bma)}")
    ng_ln = q(math.log(ng_bma), 5, ROUND_FLOOR)
    vg_ln = q(math.log(vg_bma), 5, ROUND_CEILING)
    A(f"2) НГln = ln {ru(ng_bma)} = {ru(math.log(ng_bma))} ≈ {ru(ng_ln)}")
    A(f"   ВГln = ln {ru(vg_bma)} = {ru(math.log(vg_bma))} ≈ {ru(vg_ln)}")
    ng_a2 = q(float(D(nga) * D(nga)), 5, ROUND_FLOOR)
    vg_a2 = q(float(D(vga) * D(vga)), 5, ROUND_CEILING)
    A(f"3) НГa² = {ru(float(D(nga) * D(nga)))} ≈ {ru(ng_a2)};   ВГa² = {ru(float(D(vga) * D(vga)))} ≈ {ru(vg_a2)}")
    ng_12c = q(float(D(12) * D(ngc)), 4, ROUND_FLOOR)
    vg_12c = q(float(D(12) * D(vgc)), 4, ROUND_CEILING)
    A(f"4) НГ12c = {ru(ng_12c)};   ВГ12c = {ru(vg_12c)}")
    den_hi = q(float(D(vg_a2) + D(vg_12c)), 5, ROUND_CEILING)
    den_lo = q(float(D(ng_a2) + D(ng_12c)), 5, ROUND_FLOOR)
    A(f"5) НГ(a²+12c) = {ru(vg_a2)} + {ru(vg_12c)} = {ru(den_hi)}")
    A(f"   ВГ(a²+12c) = {ru(ng_a2)} + {ru(ng_12c)} = {ru(den_lo)}")
    ngZ = q(ng_ln / den_hi, 5, ROUND_FLOOR)
    vgZ = q(vg_ln / den_lo, 5, ROUND_CEILING)
    A(f"6) НГZ = {ru(ng_ln)} / {ru(den_hi)} = {ru(ng_ln / den_hi)} ≈ {ru(ngZ)}")
    A(f"   ВГZ = {ru(vg_ln)} / {ru(den_lo)} = {ru(vg_ln / den_lo)} ≈ {ru(vgZ)}")
    A("")
    A(f"Ответ: {ru(ngZ)} < Z < {ru(vgZ)},  т.е.  {ru(q(ngZ, 3, ROUND_FLOOR))} < Z < {ru(q(vgZ, 3, ROUND_CEILING))}")
    A("")

    A("=" * 50)
    A("ВЫВОД")
    A("=" * 50)
    A("1) по правилам подсчёта цифр:       Z ≈ " + ru(m1_ans))
    A("2) по методу границ погрешностей:   Z = " + ru(q(v6, 3)) + " ± 0,001")
    A("3) по способу границ:               " + ru(q(ngZ, 3, ROUND_FLOOR)) + " < Z < " + ru(q(vgZ, 3, ROUND_CEILING)))
    A("")
    A(f"Результаты всех трёх способов согласуются между собой и накрывают")
    A(f"контрольное значение Z = {ru(z_true, 5)}. Различие методов:")
    A("— способ 1 даёт лишь количество верных цифр, без оценки погрешности;")
    A("— способ 2 даёт значение с гарантированной предельной погрешностью;")
    A("— способ 3 даёт двустороннюю гарантию, интервал получается шире.")
    return "\n".join(L)


def main():
    if hasattr(sys.stdout, "reconfigure"):
        try:
            sys.stdout.reconfigure(encoding="utf-8")
        except Exception:
            pass
    L = []
    L.append("ЛАБОРАТОРНАЯ РАБОТА №1 — ВАРИАНТ 2")
    L.append("Погрешности приближённых вычислений")
    L.append("")
    task1(L)
    task2(L)
    report = "\n".join(L)
    with open(REPORT, "w", encoding="utf-8-sig") as f:
        f.write(report)
    print(report)
    print(f"\n[Отчёт сохранён: {REPORT}]")


if __name__ == "__main__":
    main()
