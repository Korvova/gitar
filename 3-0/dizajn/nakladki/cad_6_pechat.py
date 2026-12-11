# -*- coding: utf-8 -*-
# CAD-МОДЕЛЬ ДЕКИ, шаг 6: как класть детали на стол принтера. Для каждой детали перебираются положения («что вниз»),
# по сетке считается: площадь опоры на стол, площадь нависающих граней (смотрят вниз круче 45° и не лежат на столе), высота печати.
# Вход: stl_nakladki/detal_NN.stl и detali.npz, печатные детали схемы 2 из stl_shema2/shema2_NN.stl. Выход: cad_pechat.txt.   Запуск: python cad_6_pechat.py
import os, numpy as np, trimesh
H = os.path.dirname(os.path.abspath(__file__)); A = np.load(os.path.join(H, "stl_nakladki", "detali.npz")); IM = [str(x) for x in A["imena"]]; OUT = []
POL = {"внутренней гранью вниз": lambda nm: np.array([-1.0, 0, 0]) if "левый" in nm else np.array([1.0, 0, 0]), "низом вниз": lambda nm: np.array([0, 0, 1.0]), "верхом вниз": lambda nm: np.array([0, 0, -1.0]),
       "торцом у грифа вниз": lambda nm: np.array([0, 1.0, 0]), "торцом у хвоста вниз": lambda nm: np.array([0, -1.0, 0])}
def P(s): print(s); OUT.append(s)
P("Как класть детали на стол (нависание — грани, что смотрят вниз круче 45° и не лежат на столе):")
PS = os.path.join(H, "stl_shema2"); IMS = [str(x) for x in np.load(os.path.join(PS, "detali.npz"))["imena"]]
PECH = ("Салазки привода", "Шестерня m1 z12", "Толкатель 1 (с рейкой)", "Толкатель 2 (к платформе)", "Крышка канала 1", "Крышка канала 2", "Кожух моторов у порожка", "Кожух моторов у деки",
        "Низ кожуха у порожка (выступ под руку)", "Стенка у тележек левая", "Стенка у тележек правая")   # печатные детали схемы 2 (гриф-плита стальная, мотор, «условно» и « — выдвинут» — нет)
SPIS = [(nm, os.path.join(H, "stl_nakladki", "detal_%02d.stl" % i)) for i, nm in enumerate(IM)] + [(nm, os.path.join(PS, "shema2_%02d.stl" % i)) for i, nm in enumerate(IMS) if nm in PECH]
for k, (nm, f) in enumerate(SPIS):
    if k == len(IM): P("Печатные детали схемы 2 (stl_shema2):")
    if not os.path.exists(f): continue
    m = trimesh.load(f); n = m.face_normals; ar = m.area_faces; c = m.triangles_center; res = []
    for pn, fu in POL.items():
        if ("внутренней" in pn) != nm.startswith("Бок") and "внутренней" in pn: continue
        up = fu(nm); h = m.vertices @ up; h0 = h.min(); hc = c @ up - h0; vniz = n @ up; opora = ar[(hc < 0.25) & (vniz < -0.95)].sum(); nav = ar[(vniz < -0.7072) & (hc >= 0.25)].sum(); res.append((nav, pn, opora, h.max() - h0))
    res.sort(); P("  %s:" % nm)
    for nav, pn, opora, vys in res: P("     %-26s нависает %6.1f см², опора на стол %6.1f см², высота печати %5.1f мм" % (pn + ":", nav / 100, opora / 100, vys))
open(os.path.join(H, "cad_pechat.txt"), "w", encoding="utf-8").write("\n".join(OUT) + "\n")
