# -*- coding: utf-8 -*-
# ГЛАДКИЕ НАКЛАДКИ, шаг 1: снять с деки полную сетку (со всеми модификаторами) в файл deka_polnaya.npz.
# Файл владельца «накладки.blend» открывается ТОЛЬКО для чтения (ничего не сохраняется).
# Запуск: blender -b <накладки.blend> -P gladkie_1_deka.py -- <эта папка>
import bpy, sys, os, numpy as np
H = sys.argv[sys.argv.index("--") + 1]
dk = next(o for o in bpy.data.objects if o.name.startswith("ДЕКА"))
dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(dk.evaluated_get(dg)); me.transform(dk.matrix_world); me.calc_loop_triangles()
V = np.empty(len(me.vertices) * 3, dtype=np.float64); me.vertices.foreach_get("co", V); V = V.reshape(-1, 3)
F = np.empty(len(me.loop_triangles) * 3, dtype=np.int32); me.loop_triangles.foreach_get("vertices", F); F = F.reshape(-1, 3)
np.savez_compressed(os.path.join(H, "deka_polnaya.npz"), v=V, f=F)
print("дека «%s»: вершин %d, треугольников %d; габариты x %.1f…%.1f, y %.1f…%.1f, z %.1f…%.1f" % (dk.name, len(V), len(F), V[:, 0].min(), V[:, 0].max(), V[:, 1].min(), V[:, 1].max(), V[:, 2].min(), V[:, 2].max()))
print("модификаторы:", [(m.name, m.type, m.show_viewport) for m in dk.modifiers])
for o in bpy.data.objects:
    if "накладка" in o.name.lower(): print("  накладка владельца:", o.name, len(o.data.vertices), "вершин")
