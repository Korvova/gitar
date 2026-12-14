# -*- coding: utf-8 -*-
# ЛЮФТЫ ДОСКИ-КЛАВИШИ (14.12.2026). Вопрос владельца: «Доска-клавиша норм будет стоять? она не будет хлюпка, не сорвётся, не будет дёргаться,
# крутиться? По факту в идеале мы должны вставить, закрутить, и она должна только щёлкаться, а не болтаться хлюпко».
# Считает, на сколько доска может сдвинуться или повернуться из покоя, пока не упрётся в неподвижные детали (держатель со столбиками, обе
# боковины, втулка, болт, корпус кнопки; шток кнопки — пружина, считается отдельно). Считан крайний узел блока как он есть
# (platforma_10_kreplenie.py): доска лежит ребром в угловых гнёздах боковин.
# Что было раньше (тот же расчёт, заходы 15–16): без зацепа — вперёд 0,22 мм до буртика втулки (он ниже оси кнопки и доску не держит), в плане
# упора нет; с зацепом 0,4 мм — вперёд и в плане 0,02 мм. Зацеп 0,4 мм владелец счёл хлипким («надо увеличить до 2 мм») — теперь ребро 1,9 мм.
# В рабочей папке ничего не меняет.
# Запуск: python platforma_11_lyufty.py <папка nakladki> <корень копии репозитория> <папка для временных stl>
import os, sys, math, numpy as np
NAKL, ROOT, OUT = sys.argv[1], sys.argv[2], sys.argv[3]; os.makedirs(OUT, exist_ok=True)
sys.argv = [sys.argv[0], ROOT]; sys.path.insert(0, NAKL); sys.dont_write_bytecode = True
import platforma_10_kreplenie as p10
from build123d import *
import trimesh, manifold3d as m3
kp, bl, mk = p10.kp, p10.bl, p10.mk
C = (0.0, p10.Y_OS, p10.Z_OS)                                      # точка на оси качания: передний нижний угол ребра доски
X_OPL, X_OPP = -(kp.X_OP0 + kp.X_D) / 2, (kp.X_OP0 + kp.X_D) / 2   # середины опор на боковинах


def mf(b, name):
    """build123d → manifold (через stl)"""
    p = os.path.join(OUT, name + ".stl"); export_stl(b, p, tolerance=0.004, angular_tolerance=0.05)
    t = trimesh.load(p, process=True)
    m = m3.Manifold(m3.Mesh(vert_properties=np.asarray(t.vertices, np.float32), tri_verts=np.asarray(t.faces, np.uint32)))
    assert m.status() == m3.Error.NoError and abs(m.volume() - b.volume) < 0.01 * b.volume + 0.02, (name, m.status(), m.volume(), b.volume)
    return m


def pov(m, os_, grad, c):
    """поворот вокруг оси x, y или z, проходящей через точку c"""
    r = {"x": [grad, 0, 0], "y": [0, grad, 0], "z": [0, 0, grad]}[os_]
    return m.translate([-c[0], -c[1], -c[2]]).rotate(r).translate(list(c))


def hod(K, dvig, fixed, tmax, n=60, eps=2e-3):
    """Свободный ход: до какого t доска, сдвинутая на dvig(K, t), не врезается ни в одну неподвижную деталь глубже, чем в исходном положении."""
    base = {nm: (K ^ f).volume() for nm, f in fixed}
    def bad(t):
        k = dvig(K, t)
        for nm, f in fixed:
            if (k ^ f).volume() > base[nm] + eps: return nm
        return None
    lo, hi, who = 0.0, None, None
    for i in range(1, n + 1):
        t = tmax * i / n; w = bad(t)
        if w: hi, who = t, w; break
        lo = t
    if hi is None: return tmax, None
    for _ in range(16):
        mid = (lo + hi) / 2; w = bad(mid)
        if w: hi, who = mid, w
        else: lo = mid
    return lo, who


def lyufty(imya, K, fixed, sht):
    """K — доска в покое; fixed — [(имя, manifold)]; sht — шток кнопки (пружина, в жёсткие упоры не входит)"""
    print("\n=== %s ===" % imya); R = {}
    D = (("вперёд, к деке", lambda k, t: k.translate([0, t, 0]), 2.0, "мм", 1.0),
         ("назад (без штока кнопки)", lambda k, t: k.translate([0, -t, 0]), 2.5, "мм", 1.0),
         ("вбок влево", lambda k, t: k.translate([-t, 0, 0]), 1.5, "мм", 1.0),
         ("вбок вправо", lambda k, t: k.translate([t, 0, 0]), 1.5, "мм", 1.0),
         ("вверх вся", lambda k, t: k.translate([0, 0, t]), 2.0, "мм", 1.0),
         ("правый конец вверх (левый лежит)", lambda k, t: pov(k, "y", -t, (X_OPL, 0, p10.Z_OS)), 4.0, "мм на правом конце", math.radians(1) * (kp.X_D - X_OPL)),
         ("левый конец вверх (правый лежит)", lambda k, t: pov(k, "y", t, (X_OPP, 0, p10.Z_OS)), 4.0, "мм на левом конце", math.radians(1) * (kp.X_D + X_OPP)),
         ("в плане: правый конец вперёд", lambda k, t: pov(k, "z", t, C), 6.0, "мм на концах", math.radians(1) * kp.X_D),
         ("в плане: левый конец вперёд", lambda k, t: pov(k, "z", -t, C), 6.0, "мм на концах", math.radians(1) * kp.X_D),
         ("передний край вверх от покоя", lambda k, t: pov(k, "x", t, C), 8.0, "мм на переднем крае", math.radians(1) * (kp.Y_P - p10.Y_OS)))
    for nm, dv, tmax, ed, k_mm in D:
        t, who = hod(K, dv, fixed, tmax); R[nm] = (t * k_mm, who)
        print("   %-36s %5.2f %s%s — %s" % (nm, t * k_mm, ed, "" if ed == "мм" else " (%.2f°)" % t, ("упор: " + who) if who else "упора нет в пределах расчёта"))
    t, who = hod(K, lambda k, t: k.translate([0, -t, 0]), [("шток кнопки", sht)], 1.0); print("   %-36s %5.2f мм — дальше шток кнопки (пружина)" % ("назад до штока кнопки", t))
    return R


if __name__ == "__main__":
    _t = m3.Manifold.cube([1, 1, 1]).translate([10, 10, 0]); _b = lambda m: m.bounding_box()                # знаки поворотов: +x — передний край вверх, −y — правый конец вверх, +z — правый конец вперёд
    assert _b(pov(_t, "x", 5, (0, 0, 0)))[5] > 1.5 and _b(pov(_t, "y", -5, (0, 0, 0)))[5] > 1.5 and _b(pov(_t, "z", 5, (0, 0, 0)))[4] > 11.5, "знаки поворотов"
    vt, bt = mk.vtulka(), mk.bolt(); kn, sht = kp.knopka(); kl0, dk, bL, bP = p10.klavisha(), p10.derzhatel_kraj(), p10.bokovina(-1), p10.bokovina(1)
    yp = (p10.TY0 + p10.TY1) / 2
    print("числа: ось качания y %.2f, z %.2f; ось кнопки z %.2f (плечо %.1f); палец давит на середину верха тележки, y %.1f, плечо %.2f; чтобы доска качалась, а не ехала, опора должна дать вперёд-назад %.2f от силы пальца"
          % (p10.Y_OS, p10.Z_OS, kp.Z_KN, p10.PLECHO, yp, yp - p10.Y_OS, (yp - p10.Y_OS) / p10.PLECHO))
    K = mf(kp.nazhat(kl0, -kp.A0), "K"); fixed = [("держатель (опора, столбики)", mf(dk, "dk")), ("боковина левая", mf(bL, "bL")), ("боковина правая", mf(bP, "bP")), ("втулка", mf(vt, "vt")), ("болт", mf(bt, "bt")), ("корпус кнопки", mf(kn, "kn"))]
    R = lyufty("Крайний узел: доска с ребром %.1f × %.1f мм в угловых гнёздах боковин" % (p10.Y_OS - kp.Y_Z, p10.H_REB), K, fixed, mf(sht, "sht"))
    t, who = R["вперёд, к деке"]; bb = (K.translate([0, t + 0.05, 0]) ^ dict(fixed)[who]).bounding_box()
    print("   где упёрлось при ходе вперёд (%s): x %.1f…%.1f, z %.1f…%.1f; ось качания на z %.2f, ось кнопки на z %.2f" % (who, bb[0], bb[3], bb[2], bb[5], p10.Z_OS, kp.Z_KN))
    hst = p10.Z_VST - p10.Z_OS
    for nm in ("правый конец вверх (левый лежит)", "левый конец вверх (правый лежит)"):
        L = R[nm][0] * (X_OPP - X_OPL) / ((kp.X_D - X_OPL) if nm.startswith("правый") else (kp.X_D + X_OPP))
        print("стенка гнезда %.2f мм: «%s» — у дальней опоры доска поднимается на %.2f мм, за стенкой остаётся %.2f мм ребра" % (hst, nm, L, hst - L))
    vp = max(R[n][0] for n in ("в плане: правый конец вперёд", "в плане: левый конец вперёд")); ok = R["вперёд, к деке"][0] < 0.05 and vp < 0.05
    print("ИТОГ: ход вперёд %.2f мм, поворот в плане %.2f мм на концах — %s" % (R["вперёд, к деке"][0], vp, "доска вперёд не едет и не крутится" if ok else "ПЛОХО"))
