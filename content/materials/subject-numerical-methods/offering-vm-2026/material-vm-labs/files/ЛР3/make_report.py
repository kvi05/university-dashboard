# -*- coding: utf-8 -*-
"""
Генератор отчета Отчет_ЛР3.docx по результатам solution.py (вариант 2).
Запуск:  python make_report.py
"""
import os
import subprocess
import sys

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor

import solution as s

EPS_MPI = 0.001                     # точность для МПИ (п. 2 задания)
EPS_HI = 1e-6                       # точность для Ньютона и Стеффенсена
A, B = -1.0, 0.0                    # отрезок локализации основного корня
A2, B2 = 1.0, 2.0                   # отрезок второго корня
HERE = os.path.dirname(os.path.abspath(__file__))

f4 = lambda v: f"{v:.4f}"
f6 = lambda v: f"{v:.6f}"


# ----------------------------- вычисления ------------------------------------
fA, fB = float(s.f(A)), float(s.f(B))
dA, dB = float(s.df1(A)), float(s.df1(B))
ddA, ddB = float(s.df2(A)), float(s.df2(B))

x_mpi, tbl_mpi, Q, t, q = s.mpi(A, B, EPS_MPI)
x_start = s.newton_start(A, B)
x_new, tbl_new = s.one_point_method(s.newton_step, x_start, EPS_HI)
x_st, tbl_st = s.one_point_method(s.steffensen_step, x_start, EPS_HI)

x_mpi2, tbl_mpi2, Q2, t2, q2 = s.mpi(A2, B2, EPS_HI)
x_start2 = s.newton_start(A2, B2)
x_new2, tbl_new2 = s.one_point_method(s.newton_step, x_start2, EPS_HI)
x_st2, tbl_st2 = s.one_point_method(s.steffensen_step, x_start2, EPS_HI)


def iter_rows(tbl, nd):
    """Строки таблицы итераций [(k, x_k, f(x_k), |dx|)]."""
    return [[k, f"{x:.{nd}f}", f"{fx:.{nd}f}",
             "—" if dx is None else f"{dx:.{nd}f}"]
            for k, x, fx, dx in tbl]


def run_program(eps, x0, x1):
    env = dict(os.environ, PYTHONIOENCODING="utf-8")
    res = subprocess.run([sys.executable, "-X", "utf8", "solution.py",
                          str(eps), str(x0), str(x1)],
                         capture_output=True, cwd=HERE, env=env)
    return res.stdout.decode("utf-8").rstrip().split("\n")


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
ttl = doc.add_heading("Лабораторная работа №3", level=0)
for r in ttl.runs:
    r.font.color.rgb = RGBColor(0, 0, 0)
p("Численные методы решения нелинейных уравнений",
  bold=True, align=WD_ALIGN_PARAGRAPH.CENTER)
p("Вариант 2", bold=True, align=WD_ALIGN_PARAGRAPH.CENTER)

# ---- задание ----
heading("Задание", 1)
p("Дано нелинейное уравнение f(x) = cos x − e^(−x) + 0.5 = 0.")
p("1. Локализовать корень на начальном промежутке длиной не менее 1 "
  "графическим способом.")
p("2. Выбрав в качестве начального приближения один из концов отрезка, "
  "уточнить корень методом простых итераций с точностью ε = 0.001.")
p("3. Найти с точностью 10^(−6) корень методом Ньютона.")
p("4. Найти методом по варианту (вариант 2 — метод Стеффенсена) корень "
  "с точностью 10^(−6).")
p("5. Написать программу на языке Python (функция и ее производные заданы "
  "внутри программы; с клавиатуры вводятся начальное приближение и точность; "
  "на экран выводятся график функции, приближения корня на каждом шаге "
  "и модуль разности соседних приближений).")

# ---- 1. Локализация ----
heading("1. Локализация корня", 1)
p("Строим график f(x) на отрезке [−3; 3] (рис. 1).")
grafik = os.path.join(HERE, "grafik.png")
s.plot_function(save_path=grafik)
doc.add_picture(grafik, width=Inches(5.6))
doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
p("Рис. 1. Локализация корней уравнения f(x) = 0", italic=True,
  align=WD_ALIGN_PARAGRAPH.CENTER)
p("По графику уравнение имеет два действительных корня: на отрезках "
  "[−1; 0] и [1; 2]. Для дальнейшего исследования выбираем корень на "
  "отрезке [−1; 0] длины 1. Проверяем условия:")
mono([f"f(-1) = cos(1) − e^1 + 0.5 = {fA:.4f} < 0",
      f"f(0)  = cos(0) − e^0 + 0.5 = {fB:.4f} > 0",
      f"f(-1)·f(0) = {fA:.4f}·{fB:.4f} = {fA * fB:.4f} < 0"])
p("По теореме Больцано-Коши на (−1; 0) есть хотя бы один корень. Производная "
  "f′(x) = −sin x + e^(−x) на [−1; 0] положительна "
  f"(f′(−1) = {dA:.4f}, f′(0) = {dB:.4f}, f″(x) = −cos x − e^(−x) < 0), "
  "поэтому f строго монотонна и корень на [−1; 0] единственный.")
p("Второй корень x*₂ ∈ [1; 2] ≈ 1.9342 (получен программой, см. п. 5).")

# ---- 2. МПИ ----
heading("2. Метод простых итераций (ε = 0.001)", 1)
p("Уравнение f(x) = 0 заменяем равносильным x = φ(x), где "
  "φ(x) = x − f(x)/t (формула (3.17)); |t| ≥ Q/2, Q = max|f′(x)| на [−1; 0], "
  "знак t совпадает со знаком f′.")
mono([f"f'(-1) = sin(1) + e^1 = {dA:.4f},   f'(0) = 1.0000",
      f"f''(x) = −cos(x) − e^(−x) < 0 на [−1; 0]  =>  f' убывает,",
      f"Q = max|f'(x)| = |f'(−1)| = {Q:.4f}"])
mono([f"Знак f' положительный:  t = +⌈Q/2⌉ = +{t:.0f}  (|t| = {abs(t):.0f} ≥ "
      f"Q/2 = {Q / 2:.4f})",
      f"φ(x)  = x − f(x)/{t:.0f} = x − (cos(x) − e^(−x) + 0.5)/{t:.0f}",
      f"φ'(x) = 1 − f'(x)/{t:.0f}",
      f"q = max|φ'(x)| = |φ'(−1)| = |1 − {Q:.4f}/{t:.0f}| = {q:.4f} < 1  "
      "=>  условие сходимости (3.16) выполнено"])
p("Начальное приближение — левый конец отрезка x0 = −1 (на концах |φ′| "
  f"максимальна: |φ′(−1)| = {q:.4f} > |φ′(0)| = {abs(1 - dB / t):.4f}). "
  "Итерации x_k = φ(x_(k−1)) до выполнения условия окончания (3.18) "
  "|x_k − x_(k−1)| ≤ ε; знаков после запятой — по точности плюс одна "
  "запасная цифра.")
rows_mpi = iter_rows(tbl_mpi, 4)
table(["k", "x_k", "f(x_k)", "|x_k − x_(k−1)|"], rows_mpi,
      bold_cells={(len(rows_mpi) - 1, 3)})
p(f"На шаге k = {tbl_mpi[-1][0]} выполнено |x_{tbl_mpi[-1][0]} − "
  f"x_{tbl_mpi[-1][0] - 1}| = {tbl_mpi[-1][3]:.4f} ≤ ε = {EPS_MPI}.")
p(f"Ответ (МПИ): x* ≈ {x_mpi:.3f} с точностью ε = {EPS_MPI}.", bold=True)

# ---- 3. Ньютон ----
heading("3. Метод Ньютона (ε = 10^(−6))", 1)
p("Итерационная формула (3.3): x_k = x_(k−1) − f(x_(k−1))/f′(x_(k−1)). "
  "Проверка условий сходимости на [−1; 0]: f′(x) ≥ 1 > 0 (нулей нет); "
  "f″(x) = −cos x − e^(−x) < 0 — знак сохраняется. Начальное приближение "
  "выбираем из условия f(x0)·f″(x0) > 0:")
mono([f"f''(-1) = {ddA:.4f},   f''(0) = {ddB:.4f}",
      f"f(−1)·f″(−1) = ({fA:.4f})·({ddA:.4f}) = {fA * ddA:.4f} > 0  =>  "
      "x0 = −1",
      "x_k = x_(k−1) − (cos(x_(k−1)) − e^(−x_(k−1)) + 0.5) / "
      "(−sin(x_(k−1)) + e^(−x_(k−1)))"])
rows_new = iter_rows(tbl_new, 7)
table(["k", "x_k", "f(x_k)", "|x_k − x_(k−1)|"], rows_new,
      bold_cells={(len(rows_new) - 1, 3)})
p(f"На шаге k = {tbl_new[-1][0]} выполнено |x_{tbl_new[-1][0]} − "
  f"x_{tbl_new[-1][0] - 1}| = {tbl_new[-1][3]:.7f} ≤ 10^(−6).")
p(f"Ответ (метод Ньютона): x* ≈ {x_new:.6f} с точностью 10^(−6).",
  bold=True)

# ---- 4. Стеффенсен ----
heading("4. Метод Стеффенсена — метод по варианту (ε = 10^(−6))", 1)
p("В разностном методе Ньютона шаг полагаем h_n = f(x_(k−1)) — формула "
  "(3.8). Производная не используется:")
mono(["x_k = x_(k−1) − [f(x_(k−1))]^2 / "
      "(f(x_(k−1) + f(x_(k−1))) − f(x_(k−1)))",
      f"x0 = −1 (как в методе Ньютона)"])
rows_st = iter_rows(tbl_st, 7)
table(["k", "x_k", "f(x_k)", "|x_k − x_(k−1)|"], rows_st,
      bold_cells={(len(rows_st) - 1, 3)})
p(f"На шаге k = {tbl_st[-1][0]} выполнено |x_{tbl_st[-1][0]} − "
  f"x_{tbl_st[-1][0] - 1}| = {tbl_st[-1][3]:.7f} ≤ 10^(−6).")
p(f"Ответ (метод Стеффенсена): x* ≈ {x_st:.6f} с точностью 10^(−6).",
  bold=True)

# ---- 5. Программа ----
heading("5. Программа", 1)
p("Программа solution.py (Python 3, numpy, matplotlib) реализует метод "
  "по варианту (Стеффенсена), а также МПИ и метод Ньютона. Функция f и ее "
  "производные f′, f″ заданы внутри программы; точность ε и границы отрезка "
  "локализации x0, x1 вводятся с клавиатуры (с проверкой корректности и "
  "условия f(x0)·f(x1) < 0); число выводимых знаков определяется точностью "
  "(+1 запасная цифра). На экран выводятся график f(x) для локализации "
  "корня, таблицы итераций (k, x_k, f(x_k), |x_k − x_(k−1)|) и найденные "
  "корни. Для МПИ программа сама находит Q = max|f′| и строит φ(x) = "
  "x − f(x)/t. Запуск: python solution.py (или python solution.py "
  "<eps> <x0> <x1>).")
p("Сводка результатов для корня на [−1; 0]:")
rows_summary = [
    ["МПИ, φ(x) = x − f(x)/2, q = 0.78", f"{EPS_MPI}", f"{tbl_mpi[-1][0]}",
     f"{x_mpi:.6f}"],
    ["Метод Ньютона", f"{EPS_HI}", f"{tbl_new[-1][0]}", f"{x_new:.6f}"],
    ["Метод Стеффенсена (вариант)", f"{EPS_HI}", f"{tbl_st[-1][0]}",
     f"{x_st:.6f}"],
]
table(["Метод", "ε", "итераций", "x*"], rows_summary)
p("Замечание. Уравнение имеет второй корень на [1; 2]; программа дает для "
  "него (ε = 10^(−6)):")
table(["Метод", "итераций", "x*"],
      [["МПИ (t = −1, q = 0.53)", f"{tbl_mpi2[-1][0]}", f"{x_mpi2:.6f}"],
       ["Метод Ньютона (x0 = 1)", f"{tbl_new2[-1][0]}", f"{x_new2:.6f}"],
       ["Метод Стеффенсена", f"{tbl_st2[-1][0]}", f"{x_st2:.6f}"]])

heading("Выводы", 1)
p(f"Корень уравнения f(x) = cos x − e^(−x) + 0.5 = 0 на отрезке [−1; 0] "
  f"найден тремя методами: x* ≈ {x_new:.4f}; результаты согласуются. "
  f"МПИ (q = {q:.2f}) при ε = {EPS_MPI} потребовал {tbl_mpi[-1][0]} "
  f"итераций, метод Ньютона — {tbl_new[-1][0]} итераций при ε = 10^(−6), "
  f"метод Стеффенсена — {tbl_st[-1][0]}. Ньютон и Стеффенсен сходятся "
  "квадратично, но Стеффенсен не требует вычисления производных (плюс при "
  "сложной f(x)); МПИ сходится линейно со скоростью q и требует подбора "
  "параметра t. Второй корень уравнения x*₂ ≈ 1.9342 найден программой "
  "на отрезке [1; 2].")

# ---- приложения ----
doc.add_page_break()
heading("Приложение А. Листинг программы solution.py", 1)
with open(os.path.join(HERE, "solution.py"), encoding="utf-8") as fsrc:
    mono(fsrc.read().rstrip().split("\n"), size=7.5)

doc.add_page_break()
heading("Приложение Б. Результат работы программы "
        "(ε = 0.001, x0 = −1, x1 = 0 — таблица МПИ)", 1)
mono(run_program(EPS_MPI, A, B), size=8)

doc.add_page_break()
heading("Приложение В. Результат работы программы "
        "(ε = 10^(−6), x0 = −1, x1 = 0)", 1)
mono(run_program(EPS_HI, A, B), size=8)

doc.add_page_break()
heading("Приложение Г. Результат работы программы для второго корня "
        "(ε = 10^(−6), x0 = 1, x1 = 2)", 1)
mono(run_program(EPS_HI, A2, B2), size=8)

out = os.path.join(HERE, "Отчет_ЛР3.docx")
doc.save(out)
os.remove(grafik)
print("Сохранено:", out)
