# -*- coding: utf-8 -*-
# ПОДГОТОВКА ДЕКИ ИЗ MESHY (09.12.2026). Владелец прислал две сетки «деки как надо»:
#   monolit — ref/meshy_monolith.stl: одна дека, замкнутая, чистая, тонкая (48 мм);
#   futur   — ref/meshy_futuristic.stl: дека с обрубком грифа, струнами и рамкой струн; она толще (70 мм) и именно у неё хвост «как машина сзади»
#             (снимок владельца ref/obrazec_10_hvost_mashina.png): два «фонаря», утопленная середина, снизу два выступа.
# Скрипт ставит сетку в координаты гитары (мм): x поперёк, y вдоль грифа к хвосту (дека начинается на y=470), z вверх, вставка на z=23,85;
# у futur убирает мусорные куски, отрезает обрубок грифа (срез закрывает) и сбривает струны с рамкой — их место займут наши детали.
# Запуск: blender -b --factory-startup -P meshy_podgotovka.py -- futur|monolit   →  ref/deka_<вариант>.stl, ref/deka_<вариант>.json
import bpy, bmesh, os, sys, json, math, numpy as np
H = os.path.dirname(os.path.abspath(__file__)); REF = os.path.join(H, "ref"); VAR = sys.argv[sys.argv.index("--") + 1]
P = {"monolit": dict(stl="meshy_monolith.stl", S=8.2, Zr=50.0, Yvst=-23.85 / 8.2, gryaz=False),
     "futur": dict(stl="meshy_futuristic.stl", S=292.0 / 26.537, Zr=38.7, Yvst=-2.931, gryaz=True)}[VAR]
S, Zr, Y0, Z_VST = P["S"], P["Zr"], 470.0, 23.85
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.wm.stl_import(filepath=os.path.join(REF, P["stl"])); ob = bpy.context.selected_objects[0]; me = ob.data
# Meshy: X — ширина, Y — толщина (лицо к −Y), Z — длина (0 — хвост)  →  гитара
n = len(me.vertices); co = np.empty(n * 3, np.float32); me.vertices.foreach_get("co", co); co = co.reshape(-1, 3)
V = np.column_stack([-co[:, 0] * S, Y0 + (Zr - co[:, 2]) * S, (P["Yvst"] - co[:, 1]) * S + Z_VST]).astype(np.float32); me.vertices.foreach_set("co", V.ravel()); me.update()
info = {"variant": VAR, "masshtab_mm_na_edinicu": S}
if P["gryaz"]:
    bm = bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table()
    # ---- мусорные куски: оставить самый большой
    par = list(range(len(bm.verts)))
    def nai(i):
        while par[i] != i: par[i] = par[par[i]]; i = par[i]
        return i
    for e in bm.edges:
        a, b = nai(e.verts[0].index), nai(e.verts[1].index)
        if a != b: par[a] = b
    kor = [nai(i) for i in range(len(bm.verts))]; glav = max(set(kor), key=kor.count); lish = [v for v in bm.verts if kor[v.index] != glav]; print("мусорных вершин:", len(lish)); bmesh.ops.delete(bm, geom=lish, context='VERTS')
    # ---- рамка струн на сетке: запомнить место, потом сбрить всё, что выше вставки, в средней полосе
    vys = [v.co for v in bm.verts if v.co.z > Z_VST + 3.0 and 29.5 < abs(v.co.x) < 60 and v.co.y > Y0 + 60]          # боковины рамки: струны уже неё
    if vys: info["ramka_na_setke"] = [min(c.x for c in vys), max(c.x for c in vys), min(c.y for c in vys), max(c.y for c in vys), max(c.z for c in vys) - Z_VST]; print("рамка струн на сетке: x %.1f…%.1f  y %.1f…%.1f  высота %.1f" % tuple(info["ramka_na_setke"]))
    y_k = (info["ramka_na_setke"][3] + 4.0) if vys else Y0 + 300; k = 0
    for v in bm.verts:
        if v.co.z > Z_VST and abs(v.co.x) < 41.0 and v.co.y < y_k: v.co.z = Z_VST; k += 1
    # стенки струн и рамки сложились в плоскость вставки: слить совпавшие вершины, а грани, которые при этом перевернулись лицом вниз, развернуть
    bmesh.ops.remove_doubles(bm, verts=[v for v in bm.verts if abs(v.co.z - Z_VST) < 1e-4], dist=0.02); bm.normal_update(); k2 = 0
    for f_ in bm.faces:
        if f_.normal.z < 0 and all(abs(v.co.z - Z_VST) < 1e-4 for v in f_.verts): f_.normal_flip(); k2 += 1
    print("сбрито вершин (струны и рамка): %d; развёрнуто граней: %d" % (k, k2))
    # ---- обрубок грифа: отрезать по началу деки и закрыть срез
    r = bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], dist=0.0001, plane_co=(0, Y0, 0), plane_no=(0, -1, 0), clear_outer=True, clear_inner=False)
    rez = [g for g in r["geom_cut"] if isinstance(g, bmesh.types.BMEdge)]; zap = bmesh.ops.edgeloop_fill(bm, edges=rez); print("срез: рёбер %d, закрыто граней %d" % (len(rez), len(zap.get("faces", []))))
    bmesh.ops.triangulate(bm, faces=bm.faces[:]); bmesh.ops.dissolve_degenerate(bm, dist=0.0005, edges=bm.edges[:])
    otkr = sum(1 for e in bm.edges if len(e.link_faces) != 2); print("рёбер не между двумя гранями (дырки сетки):", otkr); info["dyrok_ryober"] = otkr
    bm.to_mesh(me); bm.free(); me.update()
n = len(me.vertices); co = np.empty(n * 3, np.float32); me.vertices.foreach_get("co", co); co = co.reshape(-1, 3); nr = np.empty(n * 3, np.float32); me.vertices.foreach_get("normal", nr); nr = nr.reshape(-1, 3)
info["gabarity"] = [float(co[:, i].min()) for i in range(3)] + [float(co[:, i].max()) for i in range(3)]
print("дека «%s», мм: x %.1f…%.1f  y %.1f…%.1f  z %.1f…%.1f  (толщина %.1f)" % (VAR, co[:, 0].min(), co[:, 0].max(), co[:, 1].min(), co[:, 1].max(), co[:, 2].min(), co[:, 2].max(), np.ptp(co[:, 2])))
# ---- хвост: насколько середина утоплена относительно «фонарей» (самая задняя точка граней, смотрящих назад, по полосам x)
zc = (co[:, 2].min() + co[:, 2].max()) / 2; zad = (nr[:, 1] > 0.9) & (np.abs(co[:, 2] - zc) < 14); hv = []
for x0 in range(0, 150, 10):
    s_ = zad & (np.abs(co[:, 0]) >= x0) & (np.abs(co[:, 0]) < x0 + 10); hv.append((x0, float(co[s_, 1].max()) if s_.any() else None))
print("хвост, самая задняя точка по полосам |x|:", "  ".join("%d: %s" % (x0, "—" if y is None else "%.1f" % y) for x0, y in hv)); info["hvost_po_x"] = hv
bpy.ops.wm.stl_export(filepath=os.path.join(REF, "deka_%s.stl" % VAR)); json.dump(info, open(os.path.join(REF, "deka_%s.json" % VAR), "w", encoding="utf-8"), ensure_ascii=False, indent=1); print("готово: deka_%s.stl" % VAR)
