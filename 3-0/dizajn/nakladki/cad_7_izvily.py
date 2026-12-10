# -*- coding: utf-8 -*-
# CAD-МОДЕЛЬ ДЕКИ, шаг 7: проверка линий рёбер счётом (требование владельца: «везде линии должны быть плавные и чёткие,
# не должно быть корявости»). У каждого ребра тела длиннее 12 мм в плане меряется стрелка прогиба на базе 6 мм вдоль всей длины.
# Если её знак скачет — ребро виляет. Задуманные изгибы (излом «бутылки», талия обвода стенки) тоже попадают в список:
# у них одна-три смены знака и плавный ход; «корявое» ребро — это много смен знака подряд.
# Вход: stl_cad/rebra.npz (пишет cad_2_freecad.py). Выход: cad_izvily.txt.   Запуск: python cad_7_izvily.py
import numpy as np, os, sys
H = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.abspath(__file__)); _pechat = print; _stroki = []
def print(*a): _pechat(*a); _stroki.append(" ".join(str(x) for x in a))
rb = np.load(os.path.join(H, "stl_cad", "rebra.npz")); R = [rb[k] for k in rb.files]
def po_dline(p, h):
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]
    if s[-1] < 3 * h: return None
    t = np.arange(0, s[-1], h); return np.column_stack([np.interp(t, s, p[:, j]) for j in range(p.shape[1])])
out = []
for i, r in enumerate(R):
    if len(r) < 3: continue
    L = float(np.linalg.norm(np.diff(r, axis=0), axis=1).sum())
    if L < 12.0: continue
    q = po_dline(r, 1.0)
    if q is None or len(q) < 9: continue
    # стрелка прогиба на базе 6 мм (в плане): знак — сторона изгиба
    a, b, c = q[:-6, :2], q[3:-3, :2], q[6:, :2]; ch = c - a; n = np.column_stack([-ch[:, 1], ch[:, 0]]); n /= np.maximum(np.linalg.norm(n, axis=1), 1e-9)[:, None]; sg = np.einsum("ij,ij->i", b - 0.5 * (a + c), n)
    por = 0.02; zn = np.where(sg > por, 1, np.where(sg < -por, -1, 0)); nz = zn[zn != 0]; smen = int((np.diff(nz) != 0).sum()) if len(nz) > 1 else 0
    if smen >= 1: out.append((smen, float(np.abs(sg).max()), L, i, q[len(q) // 2], float(sg.max()), float(sg.min())))
out.sort(key=lambda t: (-t[0], -t[1]))
print("рёбер длиннее 12 мм, у которых изгиб в плане меняет сторону (стрелка на базе 6 мм больше 0,02 мм):", len(out))
for smen, mx, L, i, c, a, b in out: print("  ребро %3d: длина %6.1f мм, середина (%7.1f, %6.1f, %6.1f); смен стороны %d; стрелка от %+.3f до %+.3f мм" % (i, L, c[0], c[1], c[2], smen, b, a))

open(os.path.join(H, "cad_izvily.txt"), "w", encoding="utf-8").write("\n".join(_stroki) + "\n")
