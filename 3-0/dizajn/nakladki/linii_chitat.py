# только чтение: что лежит в файле владельца (объекты, размеры), и геометрия его контуров в мировых координатах
import bpy, sys, json
out = sys.argv[sys.argv.index("--") + 1]; dg = bpy.context.evaluated_depsgraph_get(); res = {"file": bpy.data.filepath, "objects": []}
for o in bpy.data.objects:
    d = {"name": o.name, "type": o.type, "hidden": bool(o.hide_viewport or o.hide_get()) if o.name in bpy.context.view_layer.objects else True, "loc": [round(v, 5) for v in o.matrix_world.translation], "dim": [round(v, 5) for v in o.dimensions], "mods": [m.type for m in o.modifiers] if hasattr(o, "modifiers") else []}
    if o.type == "MESH":
        d["nv"], d["ne"], d["nf"] = len(o.data.vertices), len(o.data.edges), len(o.data.polygons)
        if len(o.data.vertices) < 20000 and (o.name.startswith("Cube") or "накладк" in o.name.lower() or "лини" in o.name.lower() or o.name.startswith("Plane") or o.name.startswith("BezierCurve")):
            M = o.matrix_world; d["v"] = [[round(c, 6) for c in (M @ v.co)] for v in o.data.vertices]; d["e"] = [list(e.vertices) for e in o.data.edges]; d["f"] = [list(p.vertices) for p in o.data.polygons]
    if o.type == "CURVE":
        M = o.matrix_world; d["splines"] = [{"type": s.type, "cyclic": bool(s.use_cyclic_u), "pts": [[round(c, 6) for c in (M @ (p.co.to_3d() if hasattr(p.co, "to_3d") else p.co))] for p in (s.bezier_points if s.type == "BEZIER" else s.points)]} for s in o.data.splines]
    res["objects"].append(d)
res["annotations"] = [{"name": g.name, "layers": [l.info for l in g.layers]} for g in getattr(bpy.data, "grease_pencils", [])]
json.dump(res, open(out, "w", encoding="utf-8"), ensure_ascii=False)
