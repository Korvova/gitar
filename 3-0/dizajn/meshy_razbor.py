# -*- coding: utf-8 -*-
# РАЗБОР ДЕКИ ИЗ MESHY (09.12.2026): владелец прислал STL «как надо» (Midnight Monolith) — цельная замкнутая дека.
# Скрипт ставит сетку в координаты гитары (мм), делит её на области по резким рёбрам (заливка граней через «гладкие» рёбра)
# и рисует области разными цветами — чтобы понять, из каких панелей состоит дека и где проходят линии.
# Запуск: blender -b --factory-startup -P meshy_razbor.py -- <путь к STL> [угол, град]   →  ref/_meshy_oblasti_*.png, ref/_meshy_oblasti.txt
import bpy, bmesh, os, sys, math, random, mathutils
H = os.path.dirname(os.path.abspath(__file__)); REF = os.path.join(H, "ref")
ARGS = sys.argv[sys.argv.index("--") + 1:]; SRC = ARGS[0]; UGOL = float(ARGS[1]) if len(ARGS) > 1 else 18.0
S, Y0, DL = 8.2, 470.0, 50.0                     # масштаб: 50 единиц Meshy = 410 мм; дека начинается у грифа на y = 470
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
bpy.ops.wm.stl_import(filepath=SRC); ob = bpy.context.selected_objects[0]; me = ob.data
# Meshy: X — ширина, Y — толщина (лицо к −Y), Z — длина (0 — хвост, 50 — у грифа)  →  гитара: x поперёк, y вдоль грифа к хвосту, z вверх (лицо)
for v in me.vertices: x, y, z = v.co; v.co = (-x * S, Y0 + (DL - z) * S, -y * S)
bm = bmesh.new(); bm.from_mesh(me); n0 = len(bm.verts); bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=0.001); bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); bm.faces.ensure_lookup_table()
print("вершин: %d → %d, граней %d" % (n0, len(bm.verts), len(bm.faces)))
xs = [v.co.x for v in bm.verts]; ys = [v.co.y for v in bm.verts]; zs = [v.co.z for v in bm.verts]
print("габариты, мм: x %.1f…%.1f  y %.1f…%.1f  z %.1f…%.1f" % (min(xs), max(xs), min(ys), max(ys), min(zs), max(zs)))
# ---- области: объединяем грани через рёбра с малым двугранным углом
par = list(range(len(bm.faces)))
def nai(i):
    while par[i] != i: par[i] = par[par[i]]; i = par[i]
    return i
lim = math.radians(UGOL)
for e in bm.edges:
    if len(e.link_faces) == 2 and e.calc_face_angle(9.0) < lim:
        a, b = nai(e.link_faces[0].index), nai(e.link_faces[1].index)
        if a != b: par[a] = b
obl = {}
for f in bm.faces:
    r = nai(f.index); d = obl.setdefault(r, [0.0, mathutils.Vector(), mathutils.Vector(), 0, [1e9, -1e9, 1e9, -1e9, 1e9, -1e9]]); a = f.calc_area(); c = f.calc_center_median()
    d[0] += a; d[1] += c * a; d[2] += f.normal * a; d[3] += 1; bb = d[4]
    bb[0] = min(bb[0], c.x); bb[1] = max(bb[1], c.x); bb[2] = min(bb[2], c.y); bb[3] = max(bb[3], c.y); bb[4] = min(bb[4], c.z); bb[5] = max(bb[5], c.z)
krup = sorted(obl.items(), key=lambda kv: -kv[1][0])[:26]; nomer = {r: i for i, (r, d) in enumerate(krup)}
txt = ["угол %.0f°: областей %d; показаны 26 крупнейших (площадь мм², центр, нормаль, габариты)" % (UGOL, len(obl))]
for r, d in krup:
    c = d[1] / d[0]; nrm = (d[2] / d[0]); bb = d[4]
    txt.append("%2d: %8.0f мм²  центр (%7.1f, %6.1f, %6.1f)  нормаль (%5.2f, %5.2f, %5.2f)  x %.0f…%.0f  y %.0f…%.0f  z %.1f…%.1f" % (nomer[r], d[0], c.x, c.y, c.z, nrm.x, nrm.y, nrm.z, *bb))
open(os.path.join(REF, "_meshy_oblasti.txt"), "w", encoding="utf-8").write("\n".join(txt)); print("\n".join(txt))
# ---- раскраска и картинки
random.seed(4); cveta = [(0.85, 0.2, 0.2), (0.2, 0.6, 0.9), (0.3, 0.8, 0.3), (0.95, 0.75, 0.15), (0.7, 0.3, 0.85), (0.95, 0.5, 0.15), (0.2, 0.8, 0.75), (0.9, 0.4, 0.65)] + [(random.random(), random.random(), random.random()) for _ in range(18)]
for i, c in enumerate(cveta + [(0.42, 0.42, 0.44)]):
    m = bpy.data.materials.new("область %d" % i); m.use_nodes = True; b = m.node_tree.nodes.get("Principled BSDF"); b.inputs["Base Color"].default_value = (*c, 1); b.inputs["Roughness"].default_value = 0.6; me.materials.append(m)
for f in bm.faces: f.material_index = nomer.get(nai(f.index), 26); f.smooth = False
bm.to_mesh(me); bm.free()
w = bpy.data.worlds.new("мир"); sc.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs["Color"].default_value = (0.25, 0.25, 0.27, 1); w.node_tree.nodes["Background"].inputs["Strength"].default_value = 1.0
for rot, st in (((50, 0, 60), 2.5), ((55, 0, 230), 1.2), ((0, 0, 0), 0.8)):
    ld = bpy.data.lights.new("свет", 'SUN'); ld.energy = st; ld.angle = math.radians(8); lo = bpy.data.objects.new("свет", ld); sc.collection.objects.link(lo); lo.rotation_euler = tuple(math.radians(a) for a in rot)
cam = bpy.data.objects.new("Камера", bpy.data.cameras.new("Камера")); sc.collection.objects.link(cam); sc.camera = cam; cam.data.type = 'ORTHO'; cam.data.clip_start = 1; cam.data.clip_end = 9000
tg = bpy.data.objects.new("цель", None); sc.collection.objects.link(tg); cc = cam.constraints.new('TRACK_TO'); cc.target = tg; cc.track_axis = 'TRACK_NEGATIVE_Z'; cc.up_axis = 'UP_Y'
sc.render.engine = 'BLENDER_EEVEE'; sc.render.film_transparent = False; sc.view_settings.view_transform = 'Standard'
cy = (min(ys) + max(ys)) / 2; cz = (min(zs) + max(zs)) / 2
for name, loc, tl, rot, res, orto, povorot in (("sverhu", (0, cy, 2000), None, (0, 0, math.pi), (1200, 1640), 430.0, 0.0), ("snizu", (0, cy, 2000), None, (0, 0, math.pi), (1200, 1640), 430.0, math.pi),
                                           ("hvost", (0, 3000, cz + 60), (0, cy, cz), None, (1600, 700), 330.0, 0.0), ("3_4", (-900, 1900, 800), (0, cy, cz), None, (1600, 1100), 520.0, 0.0)):
    sc.render.resolution_x, sc.render.resolution_y = res; cam.data.ortho_scale = orto; ob.rotation_euler = (0, povorot, 0); cc.mute = tl is None
    if tl is None: cam.rotation_euler = rot
    else: tg.location = tl
    cam.location = loc; sc.render.filepath = os.path.join(REF, "_meshy_oblasti_%s.png" % name); bpy.ops.render.render(write_still=True)
print("готово")
