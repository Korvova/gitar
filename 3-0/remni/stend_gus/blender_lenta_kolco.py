# Сцена стенда «лента-кольцо»: blender -b -P blender_lenta_kolco.py → lenta_kolco.blend (STL — из lenta_kolco.py → stl_lenta/_sborka_kolco)
import bpy, os
H = os.path.dirname(os.path.abspath(__file__)); A = os.path.join(H, "stl_lenta", "_sborka_kolco")
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene; sc.unit_settings.scale_length = 0.001; sc.unit_settings.length_unit = 'MILLIMETERS'
for n, name, c in (("osnova", "основа 52 с рельсом и упорами", (0.62, 0.64, 0.68, 1)), ("zvezdochka", "звёздочка (зубья на подкладке, в гребёнку ленты)", (0.95, 0.8, 0.2, 1)),
                   ("rolik", "гладкий ролик", (0.86, 0.86, 0.88, 1)), ("telezhka", "тележка: зуб-защёлка держит оба ушка ленты", (0.15, 0.65, 0.25, 1)),
                   ("lenta", "лента PETG 0.4 × 5 кольцом (ушки на концах — под зуб тележки)", (1.0, 0.5, 0.05, 1))):
    p = os.path.join(A, n + ".stl")
    if not os.path.exists(p): continue
    bpy.ops.wm.stl_import(filepath=p); o = bpy.context.selected_objects[0]; o.name = name
    m = bpy.data.materials.new(name); m.diffuse_color = c; o.data.materials.append(m)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(H, "lenta_kolco.blend")); print("saved")
