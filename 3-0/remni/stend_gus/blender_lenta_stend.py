# Сцена стенда-пробы ленты: blender -b -P blender_lenta_stend.py → lenta_stend.blend (STL — из lenta_stend.py → stl_lenta/_sborka)
import bpy, os
H = os.path.dirname(os.path.abspath(__file__)); A = os.path.join(H, "stl_lenta", "_sborka")
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene; sc.unit_settings.scale_length = 0.001; sc.unit_settings.length_unit = 'MILLIMETERS'
for n, name, c in (("osnova", "основа с направляющими", (0.62, 0.64, 0.68, 1)), ("zvezdochka", "звёздочка Ø10 × 8 зубьев с ручкой", (0.95, 0.8, 0.2, 1)),
                   ("rolik", "гладкий ролик Ø20", (0.86, 0.86, 0.88, 1)), ("karetka", "тележка: зуб у правого края держит конец ленты", (0.15, 0.65, 0.25, 1)),
                   ("lenta", "лента 0.2 × 12: хвост → звёздочка → тележка", (1.0, 0.5, 0.05, 1))):
    if not os.path.exists(os.path.join(A, n + ".stl")): continue
    bpy.ops.wm.stl_import(filepath=os.path.join(A, n + ".stl")); o = bpy.context.selected_objects[0]; o.name = name
    m = bpy.data.materials.new(name); m.diffuse_color = c; o.data.materials.append(m)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(H, "lenta_stend.blend")); print("saved")
