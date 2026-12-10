# -*- coding: utf-8 -*-
# Картинки накладок и упрощённая сетка деки для сверки во FreeCAD. Открывает файл владельца «накладки.blend» ТОЛЬКО для чтения (не сохраняет).
# Запуск: blender -b <накладки.blend> -P nakladki_kartinki.py -- <эта папка>
import bpy, sys, os, math, mathutils
H = sys.argv[sys.argv.index("--") + 1]; STL = os.path.join(H, "stl"); IMG = os.path.join(H, "img"); os.makedirs(IMG, exist_ok=True); sc = bpy.context.scene
dk = next(o for o in bpy.data.objects if o.name.startswith("ДЕКА"))
# ---- упрощённая дека для сверки во FreeCAD
dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(dk.evaluated_get(dg)); me.transform(dk.matrix_world); ob = bpy.data.objects.new("дека для сверки", me); sc.collection.objects.link(ob)
md = ob.modifiers.new("упростить", 'DECIMATE'); md.ratio = 0.12; bpy.context.view_layer.objects.active = ob
for o in bpy.context.selected_objects: o.select_set(False)
ob.select_set(True); bpy.ops.object.modifier_apply(modifier=md.name); bpy.ops.wm.stl_export(filepath=os.path.join(STL, "deka_dlya_sverki.stl"), export_selected_objects=True); print("дека для сверки: граней", len(ob.data.polygons))
bpy.data.objects.remove(ob)
# ---- сцена: всё лишнее спрятать, тела накладок — цветом
for o in bpy.data.objects:
    if o.type == 'MESH': o.hide_render = True
CV = {"Верхняя": (0.95, 0.55, 0.15), "нижняя": (0.2, 0.72, 0.35), "Боковая": (0.25, 0.5, 0.95), "Задняя": (0.8, 0.25, 0.3), "Дно": (0.75, 0.7, 0.3)}
SDV = {"Верхняя": (-35, -10, 35), "нижняя": (-35, 20, 35), "Боковая": (-75, 0, 0), "Задняя": (0, 70, 0), "Дно": (0, 0, -70)}          # куда отодвинуть на «разобранном» виде (сторона кнопок)
tela = []
for fn in sorted(os.listdir(STL)):
    if not fn.endswith(".stl") or fn.startswith("deka_"): continue
    bpy.ops.wm.stl_import(filepath=os.path.join(STL, fn)); o = bpy.context.selected_objects[0]; o.name = fn[:-4]; k = next(k for k in CV if fn.startswith(k)); zr = "зеркальная" in fn
    m = bpy.data.materials.new(fn); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]; c = CV[k]; b.inputs["Base Color"].default_value = (*(c if not zr else tuple(min(1.0, v * 0.75 + 0.2) for v in c)), 1); b.inputs["Roughness"].default_value = 0.55
    o.data.materials.append(m); s = SDV[k]; tela.append((o, mathutils.Vector((-s[0] if zr else s[0], s[1], s[2]))))
    for p in o.data.polygons: p.use_smooth = False
kor = next(o for o in bpy.data.objects if o.name.startswith("КОРОБ")); kor.hide_render = False
sc.render.film_transparent = False; sc.world.node_tree.nodes["Background"].inputs["Strength"].default_value = 1.0; sc.view_settings.exposure = 0.0
cam = sc.camera; cam.data.type = 'ORTHO'; con = cam.constraints[0]; tg = con.target
mdk = bpy.data.materials.new("дека-призрак"); mdk.use_nodes = True; mdk.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.03, 0.03, 0.035, 1)
for name, loc, tl, scl, res, razobr, deka in (("sborka_sverhu", (-700, 1300, 520), (0, 680, 0), 560.0, (1600, 1150), False, False), ("sborka_snizu", (-650, 1250, -480), (0, 680, 0), 560.0, (1600, 1150), False, False),
                                              ("sborka_s_hvosta", (0, 1900, 90), (0, 680, -8), 380.0, (1600, 560), False, False), ("razobrano", (-700, 1300, 560), (0, 690, -15), 720.0, (1600, 1250), True, False),
                                              ("na_deke", (-700, 1300, 520), (0, 680, 0), 560.0, (1600, 1150), False, True), ("sverhu", (0, 680, 1500), None, 470.0, (1200, 1500), False, False)):
    for o, s in tela: o.location = s if razobr else (0, 0, 0)
    dk.hide_render = not deka; sc.render.resolution_x, sc.render.resolution_y = res; cam.data.ortho_scale = scl; con.mute = tl is None
    if tl is None: cam.rotation_euler = (0, 0, math.pi)
    else: tg.location = tl
    cam.location = loc; sc.render.filepath = os.path.join(IMG, "nakl_%s.png" % name); bpy.ops.render.render(write_still=True)
print("готово")
