# -*- coding: utf-8 -*-
# Проверка набора накладок: где тела врезаются друг в друга и в короб, влезают ли на стол принтера 256 × 256.
# Запуск: python nakladki_proverka.py   (нужны numpy, trimesh, manifold3d)
import os, json, itertools, numpy as np, trimesh
H = os.path.dirname(os.path.abspath(__file__)); D = json.load(open(os.path.join(H, "tela.json"), encoding="utf-8"))
T = {k: trimesh.Trimesh(np.array(v["v"]), np.array(v["f"]), process=False) for k, v in D.items() if "зеркальная" not in k}
T["Короб"] = trimesh.creation.box(extents=(145.0, 349.0, 44.4), transform=trimesh.transformations.translation_matrix((0.0, 516.0 + 174.5, -26.5 + 22.2)))
print("ПЕРЕСЕЧЕНИЯ (объём общего куска, мм³; до 50 — считай, касание):")
for a, b in itertools.combinations(T, 2):
    try: v = trimesh.boolean.intersection([T[a], T[b]], engine="manifold").volume
    except Exception as e: v = float("nan")
    if not (v < 50): print("  %-18s × %-18s %8.0f" % (a, b, v))
print("РАЗМЕРЫ И СТОЛ 256 × 256 (диагональ 362):")
for k, m in T.items():
    if k == "Короб": continue
    e = sorted(m.extents, reverse=True); pl = m.vertices[:, :2]; d = max(np.linalg.norm(pl[i] - pl[j]) for i in range(len(pl)) for j in range(i))
    print("  %-18s %4.0f × %4.0f × %3.0f мм, наибольший размах %4.0f — %s; %3.0f г PETG" % (k, e[0], e[1], e[2], d, "влезает прямо" if e[0] <= 250 else ("влезает по диагонали" if d <= 350 else "НЕ ВЛЕЗАЕТ, надо делить"), m.volume * 1.27e-3))
