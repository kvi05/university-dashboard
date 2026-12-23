# -*- coding: utf-8 -*-
"""
Генератор отчета Отчет_ЛР2.docx по результатам solution.py (вариант 2).
Запуск:  python make_report.py
"""
import math
import os
import subprocess
import sys

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.shared import Pt, RGBColor

import solution as s

EPS = 0.001
ND = 4
HERE = os.path.dirname(os.path.abspath(__file__))


# ----------------------------- вычисления ------------------------------------
def ceil1(x):
    """Округление вверх до одной значащей цифры (стил пособия: 0.000466->0.0005)."""
    if x == 0:
        return 0.0
    e = math.floor(math.log10(abs(x)))
    return math.ceil(x / 10 ** e - 1e-12) * 10.0 ** e


f4 = lambda v: f"{v:.4f}"
f6 = lambda v: f"{v:.6f}"

x_gauss, hist_g, back = s.gauss(s.A, s.b)
est = s.error_estimates(s.A, s.b)
B, c = s.to_jacobi_form(s.A, s.b)
T, tb, norm_eq, iter_eq = s.jacobi_equations(s.A, s.b, ND)
ok_dom, dom = s.dominance_lines(s.A)
q = s.mat_norm(B)
nc = s.vec_norm(c)
k0 = s.a_priori_k0(q, nc, EPS)
x_mpi, tbl_mpi = s.simple_iteration(B, c, k0)
first_ok = next(k for k, _, n in tbl_mpi if k > 0 and n < EPS)
appr = q / (1 - q) * tbl_mpi[first_ok][2]
x_rel, hist_r, T, tb = s.relaxation(s.A, s.b, EPS)
rhs = EPS * (1 - q) / nc
kmin = math.log(rhs) / math.log(q)

# суммы строк матриц для норм
row_sums = lambda M: [sum(abs(v) for v in row) for row in M]
sums_A = row_sums(s.A)
sums_Ainv = row_sums(est["Ainv"])
sums_B = row_sums(B)


# ----------------------------- документ --------------------------------------
doc = Document()
st = doc.styles["Normal"]
st.font.name = "Times New Roman"
st.font.size = Pt(12)
rpr = st.element.get_or_add_rPr()
rf = rpr.get_or_add_rFonts()
rf.set(qn("w:ascii"), "Times New Roman")
rf.set(qn("w:hAnsi"), "Times New Roman")
rf.set(qn("w:eastAsia"), "Times New Roman")


def heading(text, level=1):
    h = doc.add_heading(text, level=level)
    for r in h.runs:
        r.font.color.rgb = RGBColor(0, 0, 0)
        r.font.name = "Times New Roman"
    return h


def p(text, bold=False, italic=False, align=None):
    par = doc.add_paragraph()
    run = par.add_run(text)
    run.bold = bold
    run.italic = italic
    if align:
        par.alignment = align
    return par


def mono(lines, size=10):
    if isinstance(lines, str):
        lines = lines.split("\n")
    for ln in lines:
        par = doc.add_paragraph()
        par.paragraph_format.space_after = Pt(0)
        par.paragraph_format.space_before = Pt(0)
        run = par.add_run(ln)
        run.font.name = "Consolas"
        run.font.size = Pt(size)
        r = run._element.get_or_add_rPr().get_or_add_rFonts()
        r.set(qn("w:ascii"), "Consolas")
        r.set(qn("w:hAnsi"), "Consolas")


def table(header, rows, bold_cells=()):
    t = doc.add_table(rows=len(rows) + 1, cols=len(header))
    t.style = "Table Grid"
    for j, htxt in enumerate(header):
        run = t.rows[0].cells[j].paragraphs[0].add_run(htxt)
        run.bold = True
        run.font.size = Pt(11)
        t.rows[0].cells[j].paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.CENTER
    for i, row in enumerate(rows, start=1):
        for j, val in enumerate(row):
            run = t.rows[i].cells[j].paragraphs[0].add_run(str(val))
            if (i - 1, j) in bold_cells:
                run.bold = True
            run.font.size = Pt(11)
            t.rows[i].cells[j].paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.CENTER
    return t


# ---- титул ----
ttl = doc.add_heading("Лабораторная работа №2", level=0)
for r in ttl.runs:
    r.font.color.rgb = RGBColor(0, 0, 0)
p("Численные методы решения систем линейных алгебраических уравнений",
  bold=True, align=WD_ALIGN_PARAGRAPH.CENTER)
p("Вариант 2", bold=True, align=WD_ALIGN_PARAGRAPH.CENTER)

# ---- задание ----
heading("Задание", 1)
p("Дана система 4 уравнений с 4 неизвестными A·x = b:")
mono([f"  {s.A[i,0]:.3f}*x1 + {s.A[i,1]:.3f}*x2 + {s.A[i,2]:.3f}*x3 + "
      f"{s.A[i,3]:.3f}*x4 = {s.b[i]:.3f}" for i in range(4)])
p("1. Решить систему методом Гаусса; зная, что свободные члены имеют "
  "абсолютную погрешность Δb = 0.001, найти оценки абсолютной и относительной "
  "погрешности решения.")
p("2. Преобразовать систему к виду x = B·x + c (способ Якоби), x^(0) = 0. "
  "Найти по априорной оценке число шагов k0 для точности ε = 0.001, выполнить "
  "k0 шагов, определить фактический шаг достижения точности и апостериорную "
  "оценку погрешности.")
p("3. Решить систему методом релаксации (вариант четный) с точностью 0.001.")
p("4. Составить программу на языке Python.")

# ---- 1. Гаусс ----
heading("1. Метод Гаусса", 1)
p("Прямой ход — последовательное исключение неизвестных по формулам (2.7): "
  "a_ij^(k) = a_ij^(k-1) − (a_ik^(k-1)/a_kk^(k-1))·a_kj^(k-1), "
  "b_i^(k) = b_i^(k-1) − (a_ik^(k-1)/a_kk^(k-1))·b_k^(k-1).")
for k, U, y in hist_g:
    p(f"После исключения x{k}:", bold=True)
    mono(s.gauss_row_strings(k, U, y))
p("Обратный ход (формула (2.8)):", bold=True)
mono(back)
p("Решение системы (метод Гаусса):", bold=True)
mono("x = " + s.vec_str(x_gauss) +
     "   =>   x ≈ " + s.vec_str(x_gauss, 4))

p("Оценка погрешности решения (свободные члены заданы с Δb = 0.001).",
  bold=True)
p("Находим обратную матрицу A⁻¹ (решение 4 систем с правыми частями e1..e4), "
  "затем по формулам (2.9)–(2.10): Δx ≤ ||A⁻¹||·Δb, "
  "δx ≤ ||A||·||A⁻¹||·δb, где δb = Δb/||b||.")
mono("\n".join("  ".join(f"{est['Ainv'][i, j]:8.4f}" for j in range(4))
               for i in range(4)))
p("Нормы (кубические):")
mono([f"||A||    = max{{" + ", ".join(f"{v:.4f}" for v in sums_A) +
      f"}} = {est['norm_A']:.4f}",
      f"||A^-1|| = max{{" + ", ".join(f"{v:.4f}" for v in sums_Ainv) +
      f"}} = {est['norm_Ainv']:.4f}",
      f"||b||    = {est['norm_b']:.4f}"])
p("Оценки погрешностей:")
mono([f"δb = Δb/||b|| = 0.001/{est['norm_b']:.3f} = "
      f"{est['delta_b_rel']:.5f} <= {ceil1(est['delta_b_rel']):.4f}",
      f"Δx <= ||A^-1||·Δb = {est['norm_Ainv']:.4f}·0.001 = "
      f"{est['delta_x']:.6f} <= {ceil1(est['delta_x']):.4f}",
      f"δx <= ||A||·||A^-1||·δb = {est['norm_A']:.4f}·{est['norm_Ainv']:.4f}·"
      f"{ceil1(est['delta_b_rel']):.4f} = {est['delta_x_rel']:.6f} <= "
      f"{ceil1(est['delta_x_rel']):.4f}"])
p(f"Ответ: x = {s.vec_str(x_gauss, 3)}; предельная абсолютная погрешность "
  f"Δx ≤ {ceil1(est['delta_x']):.4f}, относительная δx ≤ "
  f"{ceil1(est['delta_x_rel']):.4f} (≈ {est['delta_x_rel'] * 100:.2f}%).")

# ---- 2. МПИ ----
heading("2. Метод простой итерации (в форме метода Якоби)", 1)
p("Для сходимости МПИ достаточно диагонального преобладания матрицы A "
  "(условие (2.17)):")
mono(dom)
p("Условие выполнено, метод Якоби сходится. Делим каждое уравнение на "
  "диагональный коэффициент (нормированная система):")
mono(norm_eq)
p("Система вида x = B·x + c (x^(0) = 0):")
mono(iter_eq + ["", "Матрица B:"] +
     ["   " + "  ".join(f"{B[i, j] + 0.0:8.4f}" for j in range(4))
      for i in range(4)] +
     ["c = " + s.vec_str(c)])
p("Проверка достаточного условия сходимости:")
mono([f"||B|| = max{{" + ", ".join(f"{v:.4f}" for v in sums_B) +
      f"}} = {q:.4f} < 1  =>  МПИ сходится"])
p(f"Априорная оценка числа итераций (2.13)–(2.14): "
  f"||x^(k) − x^(0)||_точн ≤ ||c||·||B||^k/(1 − ||B||) < ε, "
  f"||c|| = ||x^(1) − x^(0)|| = {nc:.4f}:")
mono([f"{nc:.4f}·{q:.4f}^k/(1 − {q:.4f}) < {EPS}",
      f"{q:.4f}^k < {EPS}·{1 - q:.4f}/{nc:.4f} = {rhs:.6f}",
      f"k > ln({rhs:.6f})/ln({q:.4f}) = {kmin:.2f}   =>   k0 = {k0}"])
p(f"Выполняем k0 = {k0} шагов МПИ: x^(k) = B·x^(k-1) + c.")
rows = []
for k, xk, nrm in tbl_mpi:
    rows.append([k] + [f"{v:.4f}" for v in xk] +
                ["—" if k == 0 else f"{nrm:.6f}" for _ in (0,)])
table(["k", "x1", "x2", "x3", "x4", "||x^(k)−x^(k-1)||"], rows)
p(f"Фактически норма разности ||x^(k) − x^(k-1)|| стала меньше ε = {EPS} "
  f"на шаге k = {first_ok} ({tbl_mpi[first_ok][2]:.6f} < {EPS}).")
p("Уточненная (апостериорная) оценка погрешности (2.15):")
mono([f"Δ <= ||B||/(1 − ||B||)·||x^({first_ok}) − x^({first_ok - 1})|| = "
      f"{q:.4f}/{1 - q:.4f}·{tbl_mpi[first_ok][2]:.6f} = {appr:.6f} <= "
      f"{ceil1(appr):.4f}"])
p("Решение по МПИ: x = " + s.vec_str(x_mpi, 4) +
  "  — совпадает с решением, полученным методом Гаусса, в пределах "
  "требуемой точности.")

# ---- 3. Релаксация ----
heading("3. Метод релаксации (вариант четный)", 1)
p("По нормированной системе составляем невязки (2.21); при x^(0) = 0 "
  "невязки R_i^(0) = b̃_i:")
mono(s.relaxation_formulas(T, tb) + [f"R^(0) = " + s.vec_str(tb)])
p("Шаг метода: 1) выбираем максимальную по модулю невязку R_s; "
  "2) даем s-й компоненте приращение Δx_s = R_s; 3) полагаем R_s = 0 и "
  "пересчитываем невязки: R_i := R_i − ã_is·Δx_s (i ≠ s). "
  "Повторяем, пока max|R_i| ≥ ε; решение накапливается как сумма приращений "
  "x_i. Окончание (2.24): |R_i| < ε = 0.001 для всех i.")
rows, bold_cells = [], set()
for row_i, (k, xk, Rk, st_, delta) in enumerate(hist_r):
    rows.append([k] + [f"{v:.4f}" for v in xk] + [f"{v:.4f}" for v in Rk] +
                ["—" if st_ < 0 else f"x{st_ + 1} += {delta:.4f}"])
    smax = int(max(range(4), key=lambda j: abs(Rk[j])))
    if abs(Rk[smax]) >= EPS:
        bold_cells.add((row_i, 5 + smax))
table(["k", "x1", "x2", "x3", "x4", "R1", "R2", "R3", "R4", "шаг"],
      rows, bold_cells)
p(f"На шаге k = {hist_r[-1][0]} все невязки стали меньше ε = {EPS}; "
  "метод заканчивает работу. Суммируя приращения, получаем решение:")
p("Решение (релаксация): x = " + s.vec_str(x_rel, 4) +
  "  — согласуется с результатами метода Гаусса и МПИ.")

# ---- 4. Программа ----
heading("4. Программа", 1)
p("Программа solution.py (Python 3, библиотека numpy) реализует все три "
  "метода. В соответствии с требованиями задания матрица A и вектор b заданы "
  "внутри программы; точность ε вводится с клавиатуры (с проверкой "
  "корректности), число выводимых знаков после запятой определяется "
  "автоматически. Программа выводит: проверку условия сходимости, "
  "преобразованную систему, таблицу итераций x^(k) с нормами разностей, "
  "а для релаксации — таблицу невязок. Запуск: python solution.py "
  "(или python solution.py 0.001).")
p("Сводка результатов:")
table(["Метод", "Решение x"],
      [["Гаусс", s.vec_str(x_gauss, 4)],
       ["МПИ (Якоби), k0 = %d" % k0, s.vec_str(x_mpi, 4)],
       ["Релаксация, %d шагов" % hist_r[-1][0], s.vec_str(x_rel, 4)]])

heading("Выводы", 1)
p(f"Система решена тремя методами; результаты согласуются: "
  f"x ≈ {s.vec_str(x_gauss, 3)}. Погрешность свободных членов Δb = 0.001 "
  f"приводит к погрешности решения не более Δx ≈ "
  f"{ceil1(est['delta_x']):.4f} (δx ≈ {ceil1(est['delta_x_rel']):.4f}, "
  f"т.е. ≈ {est['delta_x_rel'] * 100:.1f}%): матрица хорошо обусловлена "
  f"(||A||·||A⁻¹|| ≈ {est['norm_A'] * est['norm_Ainv']:.2f}). "
  f"Для МПИ априорная оценка дала k0 = {k0} итераций, фактическая точность "
  f"ε = 0.001 достигнута уже на шаге {first_ok}; апостериорная оценка "
  f"погрешности Δ ≈ {appr:.6f}. Метод релаксации сошелся за "
  f"{hist_r[-1][0]} шагов.")

# ---- приложения ----
doc.add_page_break()
heading("Приложение А. Листинг программы solution.py", 1)
with open(os.path.join(HERE, "solution.py"), encoding="utf-8") as f:
    mono(f.read().rstrip().split("\n"), size=7.5)

doc.add_page_break()
heading("Приложение Б. Результат работы программы (ε = 0.001)", 1)
env = dict(os.environ, PYTHONIOENCODING="utf-8")
res = subprocess.run([sys.executable, "-X", "utf8", "solution.py", "0.001"],
                     capture_output=True, cwd=HERE, env=env)
mono(res.stdout.decode("utf-8").rstrip().split("\n"), size=8)

out = os.path.join(HERE, "Отчет_ЛР2.docx")
doc.save(out)
print("Сохранено:", out)
