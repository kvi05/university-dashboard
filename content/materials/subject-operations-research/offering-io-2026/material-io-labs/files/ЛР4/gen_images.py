# -*- coding: utf-8 -*-
"""Генерация иллюстраций для отчёта ЛР4 (вариант 2)."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lr4_variant2 import (H_ROWS, V_ROWS, NX, NY, W, H, A, B,
                          c_hor, c_ver, F, d, path, total_dp)
from PIL import Image, ImageDraw, ImageFont

CELL = 95
M = 70
Wpx, Hpx = M * 2 + NX * CELL, M * 2 + NY * CELL

def font(sz, bold=False):
    name = 'arialbd.ttf' if bold else 'arial.ttf'
    return ImageFont.truetype(os.path.join(r'C:\Windows\Fonts', name), sz)

def px(i, j):  # узел (i,j) -> координаты на холсте (y переворачивается)
    return (M + i * CELL, M + (NY - j) * CELL)

def base_canvas():
    img = Image.new('RGB', (Wpx, Hpx), 'white')
    dr = ImageDraw.Draw(img)
    for i in range(W):
        dr.line([px(i, 0), px(i, NY)], fill=(160, 160, 160), width=2)
    for j in range(H):
        dr.line([px(0, j), px(NX, j)], fill=(160, 160, 160), width=2)
    return img, dr

def frame(dr):
    dr.rectangle([M - 3, M - 3, Wpx - M + 3, Hpx - M + 3], outline='black', width=4)
    fA = font(26, True)
    ax, ay = px(*A); bx, by = px(*B)
    dr.text((ax - 26, ay + 8), 'A', fill='blue', font=fA)
    dr.text((bx + 8, by - 34), 'B', fill='blue', font=fA)

# --- Рис. 1: карта стоимостей ---
img, dr = base_canvas()
f1 = font(19)
for j in range(H):
    for i in range(NX):
        x1, y1 = px(i, j); x2, y2 = px(i + 1, j)
        mx, my = (x1 + x2) // 2, y1
        dr.rectangle([mx - 17, my - 26, mx + 17, my - 4], fill='white')
        dr.text((mx - len(str(c_hor(i, j))) * 6, my - 24), str(c_hor(i, j)), fill=(200, 0, 0), font=f1)
for j in range(NY):
    for i in range(W):
        x1, y1 = px(i, j); x2, y2 = px(i, j + 1)
        mx, my = x1, (y1 + y2) // 2
        dr.rectangle([mx - 20, my - 11, mx - 2, my + 11], fill='white')
        dr.text((mx - 19, my - 11), str(c_ver(i, j)), fill=(0, 0, 160), font=f1)
frame(dr)
img.save(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'ris1_stoimosti.png'))

# --- Рис. 2: значения F в узлах и стрелки условно-оптимальных ходов ---
img, dr = base_canvas()
f2 = font(20, True); f2s = font(15)
for j in range(H):
    for i in range(W):
        x, y = px(i, j)
        dr.ellipse([x - 21, y - 21, x + 21, y + 21], fill='white', outline=(120, 120, 120))
        txt = str(F[i][j])
        w = dr.textlength(txt, font=f2)
        dr.text((x - w / 2, y - 13), txt, fill='black', font=f2)
for j in range(H):
    for i in range(W):
        mv = d[i][j]
        if not mv:
            continue
        x, y = px(i, j)
        L = 30
        if mv == 'R':
            x2, y2 = x + L, y
            head = [(x2, y2), (x2 - 10, y2 - 7), (x2 - 10, y2 + 7)]
        else:
            x2, y2 = x, y - L
            head = [(x2, y2), (x2 - 7, y2 + 10), (x2 + 7, y2 + 10)]
        dr.line([x, y, x2, y2], fill=(0, 140, 0), width=3)
        dr.polygon(head, fill=(0, 140, 0))
frame(dr)
dr.text((M, 12), 'F(i,j) — условно оптимальные затраты; стрелки — оптимальные ходы', fill=(0, 90, 0), font=f2s)
img.save(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'ris2_F.png'))

# --- Рис. 3: оптимальный маршрут ---
img, dr = base_canvas()
f3 = font(19)
for j in range(H):
    for i in range(NX):
        x1, y1 = px(i, j); mx = (x1 + px(i + 1, j)[0]) // 2
        dr.text((mx - 6, y1 - 22), str(c_hor(i, j)), fill=(255, 160, 160), font=f3)
for j in range(NY):
    for i in range(W):
        y1 = px(i, j)[1]; my = (y1 + px(i, j + 1)[1]) // 2
        dr.text((px(i, j)[0] - 20, my - 10), str(c_ver(i, j)), fill=(170, 170, 255), font=f3)
pts = [px(i, j) for i, j in path]
dr.line(pts, fill=(220, 0, 0), width=6)
for k in range(len(pts) - 1):
    x1, y1 = pts[k]; x2, y2 = pts[k + 1]
    mx, my = (x1 + x2) / 2, (y1 + y2) / 2
    c = c_hor(*path[k]) if x2 > x1 else c_ver(*path[k])
    box = [mx - 15, my - 13, mx + 15, my + 13]
    dr.rectangle(box, fill='white', outline=(220, 0, 0), width=2)
    t = str(c); w = dr.textlength(t, font=f3)
    dr.text((mx - w / 2, my - 11), t, fill=(220, 0, 0), font=f3)
frame(dr)
img.save(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'ris3_put.png'))
print('OK: ris1_stoimosti.png, ris2_F.png, ris3_put.png')
