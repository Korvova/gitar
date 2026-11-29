# Сборка стенда гусеницы для просмотра: blender -b -P blender_stend_gus.py
# 29.11: показан вариант с разомкнутым ремнём (концы в тележке под прижимом); старый (кольцо с ушками-пилами) — в коллекции «старый вариант», скрыт
import bpy, os
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene; sc.unit_settings.scale_length = 0.001; sc.unit_settings.length_unit = 'MILLIMETERS'
HERE = r"C:\App\gitar\3-0\remni\stend_gus"
old = bpy.data.collections.new("старый вариант (кольцо с ушками-пилами)"); sc.collection.children.link(old)
v2 = bpy.data.collections.new("вариант 2 (крышка-клавиша, концы под прижимом)"); sc.collection.children.link(v2)
PARTS = (("osnova", "дно + кронштейн мотора + столбики", (0.65, 0.65, 0.68, 1), None),
         ("motor", "мотор GB1806 лёжа (корпус крутится, стакан на кронштейне)", (0.08, 0.08, 0.09, 1), None),
         ("ved", "ведущий ролик Ø10 на роторе", (0.95, 0.95, 0.97, 1), None),
         ("svob", "свободный ролик Ø10 на болте М2", (0.55, 0.55, 0.6, 1), None),
         ("nat_rolik", "натяжной ролик Ø6 (поднимать на 2–5 мм по прорези стойки)", (0.1, 0.75, 0.2, 1), None),
         ("nat_trubka", "трубка натяжного на болте М2 × 12 + гайка", (0.45, 0.65, 0.85, 1), None),
         ("relsy", "направляющие: стенка + 2 планки + упоры на концах", (0.6, 0.25, 0.65, 1), None),
         ("tel3", "тележка: С-пазы на направляющие, каналы под концы ремня", (0.95, 0.8, 0.15, 1), None),
         ("prizhim3", "прижим: 2 болта М2 сквозь дырки в ремне", (0.85, 0.3, 0.2, 1), None),
         ("remen3", "ремень-полоска с дырками, концы в тележке", (0.2, 0.3, 0.9, 1), None),
         ("klavisha2", "в2: крышка-клавиша с широкой прорезью", (0.8, 0.8, 0.84, 1), v2),
         ("tel2", "в2: тележка с каналами", (0.95, 0.8, 0.15, 1), v2),
         ("prizhim", "в2: прижимная пластина", (0.85, 0.3, 0.2, 1), v2),
         ("remen_razomkn", "в2: ремень-полоска", (0.2, 0.3, 0.9, 1), v2),
         ("klavisha", "старая крышка (узкая прорезь)", (0.8, 0.8, 0.84, 1), old),
         ("tel", "старая тележка (зуб между ушками)", (0.95, 0.8, 0.15, 1), old),
         ("remen", "старый ремень-кольцо с ушками-пилами", (0.2, 0.3, 0.9, 1), old))
for f, n, c, coll in PARTS:
    bpy.ops.wm.stl_import(filepath=os.path.join(HERE, "asm", f + ".stl"))
    o = bpy.context.selected_objects[0]; o.name = n
    m = bpy.data.materials.new(n); m.diffuse_color = c; o.data.materials.append(m)
    if coll:
        for cl in o.users_collection: cl.objects.unlink(o)
        coll.objects.link(o)
for c_ in (old, v2): c_.hide_viewport = True; c_.hide_render = True
for scr in bpy.data.screens:
    for ar in scr.areas:
        for sp in ar.spaces:
            if sp.type == 'VIEW_3D':
                sp.shading.type = 'SOLID'; sp.shading.color_type = 'MATERIAL'; sp.clip_start = 0.5; sp.clip_end = 2000
                r3 = sp.region_3d; r3.view_location = (3, -8, 14); r3.view_distance = 110; r3.view_rotation = (0.82, 0.45, 0.15, 0.31)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, "stend_gus.blend")); print("saved")
