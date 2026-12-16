# -*- coding: utf-8 -*-
# ПРИКИДКА БЛОКА НА ЧЕТЫРЕ ТЕЛЕЖКИ (16.12.2026): блок на две + такой же, повёрнутый на 180° вокруг середины (0, 21) — что на что налезает и есть ли подход отвёртки
# к винтам средних венцов. Детали — stl_blok2/blok2.npz. Запуск: python blok2_12_polovinki.py
import sys, os, numpy as np, manifold3d as m3
H = os.path.dirname(os.path.abspath(__file__)); Z = np.load(os.path.join(H, "stl_blok2", "blok2.npz")); IM = [str(x) for x in Z["imena"]]
A = {n: m3.Manifold(m3.Mesh(vert_properties=np.asarray(Z["v%d" % i], np.float32), tri_verts=np.asarray(Z["f%d" % i], np.uint32))) for i, n in enumerate(IM)}
B = {n: m.rotate([0, 0, 180.0]).translate([0, 42.0, 0]) for n, m in A.items()}
print("=== что первая и вторая половина занимают вместе (мм3)")
for a in IM:
    for b in IM:
        v = (A[a] ^ B[b]).volume()
        if v > 0.05 and a <= b: bb = (A[a] ^ B[b]).bounding_box(); print("   %-16s × %-16s %8.1f   x %.1f…%.1f y %.1f…%.1f z %.1f…%.1f" % (a, b + "'", v, bb[0], bb[3], bb[1], bb[4], bb[2], bb[5]))
MOT_A = ("motor_A", "salazki_A", "perehodnik_A", "shtyk_platforma_A", "vint_motora_A", "zvezdochka1", "vint_zvezdochki1", "vinty_salazok_A")
POZ = ("doska", "telezhka", "planka", "vint_tel", "bokovina", "vinty_bok", "ushko", "lenta")                      # ставится позже
def podhod(bez_A):
    cyl = m3.Manifold.cylinder(90.0, 1.6, 1.6, 32).rotate([-90.0, 0, 0]).translate([-20.2, 16.8, 12.5]); r = []
    for half, D in (("", A), ("'", B)):
        for n, m in D.items():
            if n.startswith(POZ) or (bez_A and n in MOT_A): continue
            x = cyl ^ m
            if x.volume() > 0.01 and n != "vint_venca2": r.append((round(x.bounding_box()[1], 1), n + half))
    return sorted(r)
print("=== отвёртка Ø3,2 вдоль вала к винту среднего венца (дорожка 2), со стороны деки"); print("   все моторы стоят: мешают", podhod(False)); print("   моторов А ещё нет: мешают", podhod(True) or "ничего — проход сквозь трубку столбика соседней половины")
v2 = A["venec2"].bounding_box(); st = B["stolbik_zad2"].bounding_box(); print("   между концом вала (y 14,69) и столбиком соседней половины (y %.1f): %.1f мм; венец толщиной %.1f и втулка 1,7" % (st[1], st[1] - 14.69, v2[4] - v2[1]))
