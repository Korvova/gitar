# Запуск: blender -b knopka_palka.blend -P proverka_palka.py
# Проверка пересечений в концепте «доска с палкой»: тележка и винт по всему ходу против неподвижного, и новые детали против ленты и механики.
import bpy, bmesh, mathutils
from mathutils.bvhtree import BVHTree
sc = bpy.context.scene; sc.frame_set(1); dg = bpy.context.evaluated_depsgraph_get()

def tri(o, dx=0.0):
    e = o.evaluated_get(dg); me = e.to_mesh(); bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.triangulate(bm, faces=bm.faces)
    M = mathutils.Matrix.Translation((dx, 0, 0)) @ e.matrix_world
    v = [M @ x.co for x in bm.verts]; f = [[x.index for x in fc.verts] for fc in bm.faces]; bm.free(); e.to_mesh_clear()
    return v, f

def bvh(o, dx=0.0):
    v, f = tri(o, dx); return BVHTree.FromPolygons(v, f) if f else None, v

def zona(v):
    return "x %.1f…%.1f y %.1f…%.1f z %.2f…%.2f" % (min(p.x for p in v), max(p.x for p in v), min(p.y for p in v), max(p.y for p in v), min(p.z for p in v), max(p.z for p in v))

meshi = [o for o in bpy.data.objects if o.type == 'MESH' and not o.hide_render and not o.name.startswith(("Палец", "Кожух", "Низ кожуха", "Толкатель", "Крышка канала", "Гриф", "dno"))]
stat = [o for o in meshi if not o.name.startswith(("telezhka", "vint_telezhki", "lenta_flazhok"))]
SB = {o.name: bvh(o) for o in stat}
print("=== 1. Новые детали против механики (стоят на месте)")
nov = [o for o in stat if o.name.startswith("[")]; star = [o for o in stat if not o.name.startswith(("[", "Боковина"))]
for a in nov:
    ta, va = SB[a.name]
    for b in star:
        tb, vb = SB[b.name]
        if ta and tb:
            n = len(ta.overlap(tb))
            if n and not ("Опора доски на боковине" in a.name and b.name.startswith("ugolok")): print("ПЕРЕСЕЧЕНИЕ %-42s × %-22s (%d пар) | %s" % (a.name, b.name, n, zona(va)))   # опора — часть боковины
print("=== 2. Тележка и винт по всему ходу против неподвижного")
for u in ("1", "2", "2_zerk", "1_zerk"):
    for nm in ("telezhka" + u, "vint_telezhki" + u):
        o = bpy.data.objects[nm]; t0, v0 = bvh(o); xc = (min(p.x for p in v0) + max(p.x for p in v0)) / 2; hit = {}
        for i in range(0, 85):
            x = -21.0 + i * 0.5; t, v = bvh(o, x - xc)
            for b in stat:
                if b.name.startswith("[" + u + "] Доска") or b.name.startswith("lenta"): continue
                tb, vb = SB[b.name]
                if tb and t.overlap(tb): hit.setdefault(b.name, []).append(x)
        for k, xs in hit.items(): print("ПЕРЕСЕЧЕНИЕ %-18s × %-40s при x %.1f…%.1f | %s" % (nm, k, min(xs), max(xs), zona(v0)))
        if not hit: print("чисто      %-18s | %s" % (nm, zona(v0)))
print("=== 3. Справка: лента 1 и флажки")
for n in ("lenta1", "lenta_flazhok_A1", "lenta_flazhok_B1", "stolbik_pered1", "stolbik_rolika1", "rolik1", "zvezdochka1", "[1] Палка", "[1] Плата кнопки", "[1] Стойка кнопки: щека 1", "[1] Доска-клавиша 2,5"):
    o = bpy.data.objects.get(n)
    if o: print("%-30s %s" % (n, zona(tri(o)[0])))
