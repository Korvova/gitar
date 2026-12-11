# читать сцену блока lenta_blok2.blend (файл не меняется): объекты, коллекции, габариты; собранный блок — в npz
import bpy, sys, numpy as np
out = sys.argv[sys.argv.index("--") + 1]; sc = bpy.context.scene; dg = bpy.context.evaluated_depsgraph_get()
print("ЕДИНИЦЫ:", sc.unit_settings.system, sc.unit_settings.scale_length, "| сцен:", len(bpy.data.scenes), "| кадр", sc.frame_current)
def kol(ob): return [c.name for c in ob.users_collection]
arr = {}; imena = []; cveta = []; kols = []; vmin = np.full(3, 1e9); vmax = -vmin
for c in bpy.data.collections: print("коллекция %-40s объектов %3d, скрыта: %s" % (c.name[:40], len(c.objects), c.hide_viewport))
for ob in sc.objects:
    if ob.type != 'MESH': 
        print("  не сетка: %s (%s)" % (ob.name, ob.type)); continue
    vis = ob.visible_get(); e = ob.evaluated_get(dg); me = e.to_mesh(); me.calc_loop_triangles()
    v = np.array([e.matrix_world @ p.co for p in me.vertices]); f = np.array([t.vertices[:] for t in me.loop_triangles]); e.to_mesh_clear()
    if not len(v): continue
    col = list(ob.color) if not ob.material_slots or ob.material_slots[0].material is None else list(ob.material_slots[0].material.diffuse_color)
    print("  %-34s кол. %-28s видим %-5s вершин %6d  x %7.2f…%7.2f  y %7.2f…%7.2f  z %7.2f…%7.2f" % (ob.name[:34], ",".join(kol(ob))[:28], vis, len(v), v[:, 0].min(), v[:, 0].max(), v[:, 1].min(), v[:, 1].max(), v[:, 2].min(), v[:, 2].max()))
    if vis:
        i = len(imena); arr["v%d" % i] = v; arr["f%d" % i] = f; imena.append(ob.name); cveta.append(col[:3]); kols.append(",".join(kol(ob))); vmin = np.minimum(vmin, v.min(0)); vmax = np.maximum(vmax, v.max(0))
arr["imena"] = np.array(imena); arr["cveta"] = np.array(cveta); arr["kols"] = np.array(kols); np.savez_compressed(out, **arr)
print("ВИДИМЫХ сеток %d; общий габарит: x %.2f…%.2f, y %.2f…%.2f, z %.2f…%.2f" % (len(imena), vmin[0], vmax[0], vmin[1], vmax[1], vmin[2], vmax[2]))
