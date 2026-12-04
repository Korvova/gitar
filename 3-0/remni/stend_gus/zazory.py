# -*- coding: utf-8 -*-
r"""04.12 (владелец: «везде, где зазор, не меньше 0.5 — иначе клинит»): аудит зазоров стенда klepka4.
Неподвижные пары (0 = стоят вплотную / в пазу — отдельно), подвижные: тележка на ходу, вращение барабана и ролика.
Запуск: ..\..\..\2-0\.venv-b123d\Scripts\python zazory.py
"""
import math
from build123d import *
import klepka4 as k4
import klepka as k

LIM = 0.5
pv = k4.privod()
stat = {"дно": k.osnova(), "салазки": k.salazki(), "мотор": k.motor(), "ролик": k4.rolik()}
if k4.ROLIK_POLY: stat.update({"столбик": k4.stolbik(), "столбик передний": k4.stolbik_pered(), "винты столбика": k4.vinty_st()})
if k4.REJKA: stat["доска"] = k4.rejka()
if k4.UGOL or hasattr(k4, "ugolki"): stat.update({"уголки": k4.ugolki(), "винты уголков": k4.vinty_ug()})
stat.update(pv)
ROT = {"ролик", "платформа", "переходник", "винты", "винты нити", "барабан", "фиксатор"}   # вращаются с мотором / ролик сам по себе


def d(a, b):
    try: return a.distance_to(b)
    except Exception: return float("nan")


print("НЕПОДВИЖНЫЕ ПАРЫ (зазор 0 < d < %.1f):" % LIM)
nm = list(stat)
for i in range(len(nm)):
    for j in range(i + 1, len(nm)):
        v = d(stat[nm[i]], stat[nm[j]])
        if 0.001 < v < LIM:
            print("  %-18s ↔ %-18s %.2f%s" % (nm[i], nm[j], v, "  (вращение)" if ({nm[i], nm[j]} & ROT) else ""))

print("ВРАЩЕНИЕ (поворот вращающихся деталей 0…90°, минимум):")
ax = {"ролик": -k4.X_R}
for n in nm:
    if n not in ROT: continue
    x0 = ax.get(n, k4.X_R)
    for m in nm:
        if m in ROT or m == n: continue
        best = 99
        for a in (0, 15, 30, 45, 60, 75, 90):
            R = Pos(x0, 0, k4.Z_M) * Rot(0, a, 0) * Pos(-x0, 0, -k4.Z_M)
            best = min(best, d(R * stat[n], stat[m]))
        if 0.001 < best < LIM: print("  %-18s ↔ %-18s %.2f" % (n, m, best))

print("ТЕЛЕЖКА НА ХОДУ (x = −21…+21):")
for m in nm:
    best, bx = 99, 0
    for xc in (-21.0, -20, -15, -8, 0, 8, 15, 20, 21.0):
        v = d(k4.telezhka(xc), stat[m])
        if v < best: best, bx = v, xc
    if best < LIM: print("  тележка ↔ %-18s %.2f (x = %+.0f)" % (m, best, bx))
