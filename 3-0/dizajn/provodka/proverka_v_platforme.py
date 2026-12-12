# Пробный узел клавиши против НАСТОЯЩЕЙ платформы: клавиша (в покое и нажатая до упора), кнопка 6 × 3 × 4,3 с отогнутыми ножками, держатели — в каждом из четырёх узлов.
# Запуск: blender -b ..\nakladki\sborka_deki_7_flazhki.blend -P proverka_v_platforme.py
# Не сравниваются детали, которые всё равно переделываются: доски, уголки (боковины), тележки с винтами и флажками, наружные стенки.
import bpy, bmesh, os, json, math, mathutils
from mathutils.bvhtree import BVHTree
H = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(H, "proba"); P = json.load(open(os.path.join(D, "param.json"), encoding="utf-8"))
sc = bpy.context.scene; sc.frame_set(1); dg = bpy.context.evaluated_depsgraph_get()

def mesh_obj(o):
    e = o.evaluated_get(dg); me = e.to_mesh(); bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.triangulate(bm, faces=bm.faces)
    v = [e.matrix_world @ x.co for x in bm.verts]; f = [[x.index for x in fc.verts] for fc in bm.faces]; bm.free(); e.to_mesh_clear(); return v, f

def stl(n):
    bpy.ops.wm.stl_import(filepath=os.path.join(D, n + ".stl")); o = bpy.context.selected_objects[0]; me = o.data; bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.triangulate(bm, faces=bm.faces)
    v = [x.co.copy() for x in bm.verts]; f = [[x.index for x in fc.verts] for fc in bm.faces]; bm.free(); bpy.data.objects.remove(o); return v, f

def kub(x0, x1, y0, y1, z0, z1):
    v = [mathutils.Vector(p) for p in ((x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0), (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1))]
    return v, [(0, 3, 2), (0, 2, 1), (4, 5, 6), (4, 6, 7), (0, 1, 5), (0, 5, 4), (1, 2, 6), (1, 6, 5), (2, 3, 7), (2, 7, 6), (3, 0, 4), (3, 4, 7)]

def tochki(v, f, n=5):
    pts = list(v)
    for a, b, c in f:
        for i in range(n + 1):
            for j in range(n + 1 - i): pts.append(v[a] + (v[b] - v[a]) * (i / n) + (v[c] - v[a]) * (j / n))
    return pts

def bbox(n):
    o = bpy.data.objects[n]; v = [o.matrix_world @ mathutils.Vector(c) for c in o.bound_box]
    return [min(p[i] for p in v) for i in range(3)], [max(p[i] for p in v) for i in range(3)]

PROP = ("doska", "ugolok", "telezhka", "vint_telezhki", "lenta_flazhok", "Стенка у тележек", "vint_ugolka", "Камера")
plat = {}
for o in bpy.data.objects:
    if o.type != 'MESH' or o.hide_render or o.name.startswith(PROP) or "выдвинут" in o.name: continue
    v, f = mesh_obj(o)
    if f and min(p.y for p in v) < 480 and max(p.y for p in v) > 300: plat[o.name] = (BVHTree.FromPolygons(v, f), v)
kl = stl("klavisha_A"); DET = {"клавиша": kl, "кнопка с ножками": stl("knopka_A"), "шток кнопки": stl("shtok_A")}
def povorot(a): return mathutils.Matrix.Translation((0, P["Y_OS"], P["Z0"])) @ mathutils.Matrix.Rotation(a, 4, 'X') @ mathutils.Matrix.Translation((0, -P["Y_OS"], -P["Z0"]))
DET["клавиша"] = ([povorot(P["A0"]) @ p for p in kl[0]], kl[1])                                         # покой: доска повёрнута передним краем вверх (запас)
DET["клавиша нажата до упора"] = ([povorot(P["A0"] - P["TH_M"]) @ p for p in kl[0]], kl[1])
DET["клавиша, худший случай"] = ([povorot(-P["TH_M"] - 0.1 / 5.4) @ p for p in kl[0]], kl[1])           # кнопка короче на 0,3 мм
KRAJ, PARA = stl("derzhatel_kraj"), stl("derzhatel_para")          # держатель пары задан в осях узла 2_zerk
vsego = 0
for u in ("1", "2", "2_zerk", "1_zerk"):
    (_, by0, _), (_, by1, _) = bbox("doska" + u); (_, ry0, _), (_, ry1, _) = bbox("rolik" + u); ya = (ry0 + ry1) / 2; r = 1 if (by0 + by1) / 2 > ya else -1
    print("=== узел %s (задняя сторона к %s)" % (u, "деке" if r > 0 else "порожку"))
    det = dict(DET)
    if u in ("1", "1_zerk"): det["держатель крайнего"] = KRAJ
    if u == "2_zerk": det["держатель пары"] = PARA
    for im, (v, f) in det.items():
        w = [mathutils.Vector((-r * p.x, ya - r * p.y, p.z)) for p in v]                  # r = −1: как есть; r = +1: поворот на 180°
        t = BVHTree.FromPolygons(w, f); pts = tochki(w, f); lo = [min(p[i] for p in w) for i in range(3)]; hi = [max(p[i] for p in w) for i in range(3)]
        for n, (tb, vb) in plat.items():
            if any(min(p[i] for p in vb) > hi[i] + 1.0 or max(p[i] for p in vb) < lo[i] - 1.0 for i in range(3)): continue
            if n == "dno" and im.startswith("держатель"): continue             # стоят на полу
            if t.overlap(tb): vsego += 1; print("  ПЕРЕСЕЧЕНИЕ %-26s × %s" % (im, n)); continue
            d = min((tb.find_nearest(p)[3] or 9) for p in pts)
            if d < 0.5: print("  близко     %-26s × %-34s %.2f мм" % (im, n, d))
print("=== ИТОГ: пересечений %d" % vsego)
