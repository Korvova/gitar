# -*- coding: utf-8 -*-
# ПЛАТФОРМА С НАЖИМНЫМИ ТЕЛЕЖКАМИ (14.12.2026). Владелец: «изучи, что я дома сделал, и переделай; теперь надо сделать, чтобы тележка была
# нажимаемой, то есть если надавить — будет клик. Дома я это проработал».
# Дома (11–13.12, папка 3-0/dizajn/provodka) сделан блок «доска-клавиша с палкой»: доска, по которой едет тележка, качается на заднем нижнем ребре,
# палка от неё давит сбоку на тактовую кнопку 6 × 3 × 4,3 на стенке держателя; тележка в покое висит на ленте в 0,25 мм над доской, при нажатии
# ложится на неё и качает её — щелчок. Блок рассчитан под кожухи моторов из этой папки и стоит между ними.
# Что делает скрипт: берёт условную платформу stl_platforma/blok_flazhki_x2.npz (platforma_8_flazhki.py), убирает из неё старые доски, уголки-стойки,
# тележки с винтами и винты уголков и ставит на их место детали домашнего блока (STL из provodka/blok, раскладка — как в provodka/blender_blok.py):
# доски-клавиши, тележки, винты М2 × 5, кнопки со штоками, держатели кнопок, боковины, два жгута проводов по полу и спуски проводов от кнопок.
# Как в домашней сцене, бобышки ушек лент срезаны до 20,24, передние столбики роликов — до 13,7 (так владелец сделал на напечатанном макете).
# Оси: x поперёк грифа, y вдоль (0 — ось ленты узла 1, ленты через 14 мм), z от верха плиты грифа. Сетки, не CAD: платформа по-прежнему условная.
# КРЕПЛЕНИЕ ДОСКИ (14.12, владелец: «Да, перенеси»): если вторым аргументом дана папка с деталями из platforma_10_kreplenie.py, доски и держатели
# берутся оттуда (доска с язычком и щелью, держатели с бобышкой и столбиками-направляющими), на каждый узел добавляются втулка и болт М2 × 8.
# ОПОРЫ ДОСКИ (14.12, владелец: «максимально просто, чтобы балку просто сверху положил… без всяких корявых выступов; просто один под наклоном»):
# из той же папки берутся и боковины — с наклонными площадками вместо шипов, упоров и гребней; у доски нет пазов в торцах.
# ТЕЛЕЖКА (14.12, владелец: «возможно, ты найдёшь какой-то прям правильный вариант сборной тележки, которая будет щёлкать везде, причём хорошо»):
# из той же папки берётся плавающая тележка с ровным верхом, планка на бобышке ушка ленты, надставка бобышки и винт М2 × 6. Лента при нажатии
# стоит на месте, поэтому ролик со ступенькой и шейка звёздочки из макета (provodka/maket.py) не нужны и не перенесены.
# В конце — проверка сеток: детали блока против всей платформы (объём пересечения).
# Вход: путь к папке provodka/blok (по умолчанию ../provodka/blok рядом с этой папкой) и, если нужно крепление, путь к stl_platforma/kreplenie.
# Выход: stl_platforma/blok_klavishi_x2.npz.      Запуск: python platforma_9_klavishi.py [<путь к provodka/blok> [<путь к kreplenie>]]
import os, sys, json, numpy as np, trimesh, manifold3d as m3
H = os.path.dirname(os.path.abspath(__file__)); B = sys.argv[1] if len(sys.argv) > 1 else os.path.join(H, "..", "provodka", "blok"); KR = sys.argv[2] if len(sys.argv) > 2 else None
P = json.load(open(os.path.join(B, "param.json"), encoding="utf-8")); Z = np.load(os.path.join(H, "stl_platforma", "blok_flazhki_x2.npz"), allow_pickle=False)
UBR = ("doska", "ugolok", "telezhka", "vint_telezhki", "vint_ugolka"); imena, cveta, kols, vs, fs = [], [], [], [], []


def dob(nm, v, f, cv, kol):
    imena.append(nm); cveta.append(cv); kols.append(kol); vs.append(np.asarray(v, float)); fs.append(np.asarray(f, int))


def srez(v, f, z1):
    """оставить то, что ниже z1 (срез замкнут)"""
    m = trimesh.intersections.slice_mesh_plane(trimesh.Trimesh(v, f, process=True), plane_normal=[0, 0, -1.0], plane_origin=[0, 0, z1], cap=True); return m.vertices, m.faces


ubrano = []
for i, nm in enumerate(str(x) for x in Z["imena"]):
    if nm.startswith(UBR): ubrano.append(nm); continue
    v, f = Z["v%d" % i], Z["f%d" % i]
    if nm.startswith("lenta_flazhok_B"): v, f = srez(v, f, P["Z_BOB"])
    if nm.startswith("stolbik_pered"): v, f = srez(v, f, P["Z_STOLB"])
    dob(nm, v, f, Z["cveta"][i], str(Z["kols"][i]))
CV = {"klavisha": (0.05, 0.42, 0.16), "telezhka": (0.55, 0.42, 0.24), "vint": (0.75, 0.76, 0.80), "knopka": (0.10, 0.14, 0.75), "shtok": (0.80, 0.80, 0.82), "derzhatel_kraj": (0.95, 0.60, 0.10), "derzhatel_para": (0.95, 0.60, 0.10),
      "bokovina_L": (0.42, 0.45, 0.52), "bokovina_P": (0.42, 0.45, 0.52), "zhgut": (0.85, 0.08, 0.08), "provod": (1.0, 0.55, 0.0)}
STL = {k: trimesh.load(os.path.join(B, k + ".stl")) for k in ("klavisha", "telezhka", "vint", "knopka", "shtok", "derzhatel_kraj", "derzhatel_para", "bokovina_L", "bokovina_P")}
if KR:                                                                                                  # доска и держатели с креплением, втулка и болт
    for k in ("klavisha", "derzhatel_kraj", "derzhatel_para", "vtulka", "bolt", "bokovina_L", "bokovina_P", "telezhka", "vint", "planka", "bobyshka"):   # боковины — с гнёздами под ребро доски; тележка плавающая, с планкой
        if os.path.exists(os.path.join(KR, k + ".stl")): STL[k] = trimesh.load(os.path.join(KR, k + ".stl"))
    CV["vtulka"] = (0.90, 0.85, 0.30); CV["bolt"] = (0.75, 0.76, 0.80); CV["planka"] = (0.80, 0.70, 0.45)
    CV["bobyshka"] = tuple(float(c) for c in Z["cveta"][[str(x) for x in Z["imena"]].index("lenta_flazhok_B1")][:3])
    PK = json.load(open(os.path.join(KR, "param.json"), encoding="utf-8"))
    for k in ("Y_OS", "A0", "TH"): P[k] = PK.get(k, P[k])
    P["Z_OS"] = PK.get("Z_OS", P["Z0"]); P["PLECHO"] = PK.get("PLECHO", 5.4)
    sys.path.insert(0, H); import cad_shema2_param as SP2                                               # числа качания в cad_shema2_param.KLAV должны совпадать с узлом: по ним идут анимация и проверки
    for k in ("Y_OS", "Z_OS", "PLECHO", "A0", "TH"): assert abs(SP2.KLAV[k] - P[k]) < 1e-6, "cad_shema2_param.KLAV[%s] = %s, а в узле %s" % (k, SP2.KLAV[k], P[k])


def na_mesto(v, ya, r):
    """узел на своё место: r < 0 — как есть, r > 0 — повёрнут на 180° вокруг вертикали; ya — ось ленты"""
    v = np.asarray(v, float).copy()
    if r > 0: v[:, 0] *= -1.0; v[:, 1] *= -1.0
    v[:, 1] += ya; return v


def truba(pts, rad):
    """провод: цилиндры по отрезкам ломаной"""
    ms = [trimesh.creation.cylinder(radius=rad, segment=[pts[k], pts[k + 1]], sections=10) for k in range(len(pts) - 1)] + [trimesh.creation.icosphere(subdivisions=1, radius=rad).apply_translation(p) for p in pts[1:-1]]
    m = trimesh.util.concatenate(ms); return m.vertices, m.faces


for u, ya, r in P["UZLY"]:
    kol = "blok2_zerkalnyj" if u.endswith("_zerk") else "blok1"
    for k, nm in (("klavisha", "klavisha" + u), ("telezhka", "telezhka" + u), ("vint", "vint_telezhki" + u), ("knopka", "knopka" + u), ("shtok", "shtok" + u)): dob(nm, na_mesto(STL[k].vertices, ya, r), STL[k].faces, CV[k], kol)
    if KR:
        for k, nm in (("vtulka", "vtulka" + u), ("bolt", "bolt_doski" + u), ("planka", "planka" + u), ("bobyshka", "bobyshka" + u)):
            if k in STL: dob(nm, na_mesto(STL[k].vertices, ya, r), STL[k].faces, CV[k], kol)
    if u in ("1", "1_zerk"): dob("derzhatel_kraj" + u, na_mesto(STL["derzhatel_kraj"].vertices, ya, r), STL["derzhatel_kraj"].faces, CV["derzhatel_kraj"], kol)
    if u == "2_zerk": dob("derzhatel_para", na_mesto(STL["derzhatel_para"].vertices, ya, r), STL["derzhatel_para"].faces, CV["derzhatel_para"], "blok_klavishi")
    for s in (-1, 1):                                                                                   # провода кнопки: от ножек вниз за стенкой и по полу к ближнему жгуту
        xn = P["XK"] + s * P["N_SHAG"] / 2 - s * 1.0; yb = P["Y_ST"] - 0.45 - 0.5 * (s > 0); v, f = truba(na_mesto([(xn, yb, P["Z_KN"]), (xn, yb, 1.5), (-10.0, yb, 1.5)], ya, r), 0.35)
        dob("provod_knopki%s_%s" % (u, "a" if s < 0 else "b"), v, f, CV["provod"], kol)
for k in ("bokovina_L", "bokovina_P"): dob(k, STL[k].vertices, STL[k].faces, CV[k], "blok_klavishi")
for nm, x0, x1 in (("zhgut_L", -15.0, -9.3), ("zhgut_P", 9.3, 15.0)):                                   # жгут 6 × 3,5 мм под нижними ветвями лент, между держателями и столбиками роликов
    m = trimesh.creation.box(extents=[x1 - x0, P["Y_B"] - P["Y_A"], 3.5]); m.apply_translation([(x0 + x1) / 2, (P["Y_A"] + P["Y_B"]) / 2, 2.75]); dob(nm, m.vertices, m.faces, CV["zhgut"], "blok_klavishi")
arr = {"imena": np.array(imena), "cveta": np.array(cveta, float), "kols": np.array(kols)}
for i in range(len(imena)): arr["v%d" % i] = vs[i]; arr["f%d" % i] = fs[i]
np.savez_compressed(os.path.join(H, "stl_platforma", "blok_klavishi_x2.npz"), **arr)
allv = np.vstack(vs); tel = [vs[i] for i, nm in enumerate(imena) if nm.startswith("telezhka")]
print("убрано %d деталей (%s…); добавлено из блока %d; всего %d" % (len(ubrano), ", ".join(ubrano[:5]), len(imena) - (len(Z["imena"]) - len(ubrano)), len(imena)))
print("габарит: x %.2f…%.2f, y %.2f…%.2f, z %.2f…%.2f; верх тележек %.2f (от низа плиты грифа %.2f); доски-клавиши: верх %.2f, ось качания y %+.1f от оси ленты, z %.2f"
      % (allv[:, 0].min(), allv[:, 0].max(), allv[:, 1].min(), allv[:, 1].max(), allv[:, 2].min(), allv[:, 2].max(), max(t[:, 2].max() for t in tel), max(t[:, 2].max() for t in tel) + 2.0, P["Z1"], P["Y_OS"], P.get("Z_OS", P["Z0"])))
print("нажатие: в покое доска повёрнута передним краем вверх на %.2f°, до щелчка ещё %.2f°, до упора кнопки %.2f°; ход штока 0,25 / 0,35 мм" % (np.degrees(P["A0"]), np.degrees(P["TH"]), np.degrees(0.35 / P.get("PLECHO", 5.4))))
# ---------------------------------------------------------------- проверка сеток: детали блока против всей платформы
def mf(v, f): return m3.Manifold(m3.Mesh(vert_properties=np.asarray(v, np.float32), tri_verts=np.asarray(f, np.uint32)))


BLOK = ("klavisha", "telezhka", "vint_telezhki", "knopka", "shtok", "derzhatel", "bokovina", "vtulka", "bolt_doski", "zhgut", "provod", "planka", "bobyshka")
ZAD = (("bolt_doski", "derzhatel"), ("vint_telezhki", "lenta_flazhok"), ("vint_telezhki", "bobyshka"), ("provod", "zhgut"), ("provod", "provod"), ("knopka", "derzhatel"), ("provod", "knopka"))   # задумано: резьба, ножки в стенке, провода в жгуте
mfs = [mf(vs[i], fs[i]) for i in range(len(imena))]; bb = [(vs[i].min(0), vs[i].max(0)) for i in range(len(imena))]; ploh = []
for i, a in enumerate(imena):
    if not a.startswith(BLOK): continue
    for j, b in enumerate(imena):
        if j == i or (b.startswith(BLOK) and j < i) or np.any(bb[i][0] > bb[j][1]) or np.any(bb[j][0] > bb[i][1]): continue
        if any((a.startswith(p) and b.startswith(q)) or (a.startswith(q) and b.startswith(p)) for p, q in ZAD): continue
        v = (mfs[i] ^ mfs[j]).volume()
        if v > 0.02: ploh.append((v, a, b))
print("проверка блока: пар с пересечением больше 0,02 мм3 — %d%s" % (len(ploh), "" if not ploh else ":"))
for v, a, b in sorted(ploh, reverse=True): print("   %-24s × %-24s %.2f мм3" % (a, b, v))
print("готово: stl_platforma/blok_klavishi_x2.npz" + (" (с креплением досок)" if KR else ""))
