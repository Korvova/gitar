# Демо крепления троса к барабану: blender -b -P blender_zazhim.py [-- out.png] → baraban_zazhim.blend
import bpy, os, sys, math
H = os.path.dirname(os.path.abspath(__file__)); A = os.path.join(H, "asm_zazhim")
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene; sc.unit_settings.scale_length = 0.001; sc.unit_settings.length_unit = 'MILLIMETERS'
for n, nm, c in (("baraban", "барабан Ø9, наружная юбка 2.5", (0.95, 0.8, 0.2, 1)), ("vint", "винт М1.4 × 3 + шайба Ø3", (0.75, 0.75, 0.78, 1)),
                 ("shtyk", "штык 4.6 (платформа мотора)", (0.2, 0.75, 0.4, 1)), ("fiks", "фиксатор Ø6", (0.85, 0.3, 0.25, 1)), ("tros", "трос PE 0.4", (1.0, 0.4, 0.1, 1))):
    bpy.ops.wm.stl_import(filepath=os.path.join(A, n + ".stl")); o = bpy.context.selected_objects[0]; o.name = nm
    m = bpy.data.materials.new(nm); m.diffuse_color = c; o.data.materials.append(m)
tg = bpy.data.objects.new("ц", None); sc.collection.objects.link(tg); tg.location = (0, 0, 3)
cam = bpy.data.objects.new("Камера", bpy.data.cameras.new("Камера")); sc.collection.objects.link(cam); cam.location = (14, -12, 22); cam.data.clip_start = 0.5; cam.data.lens = 50
c = cam.constraints.new('TRACK_TO'); c.target = tg; c.track_axis = 'TRACK_NEGATIVE_Z'; c.up_axis = 'UP_Y'; sc.camera = cam
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(H, "baraban_zazhim.blend")); print("saved")
if "--" in sys.argv:
    out = sys.argv[sys.argv.index("--") + 1]
    sc.render.engine = 'BLENDER_WORKBENCH'; sh = sc.display.shading; sh.light = 'STUDIO'; sh.color_type = 'MATERIAL'; sh.show_cavity = True
    sc.world = bpy.data.worlds.new("w"); sc.world.color = (0.92, 0.93, 0.95); sc.render.resolution_x, sc.render.resolution_y = 1400, 1000
    for i, (loc, fx) in enumerate((((14, -12, 22), True), ((16, -14, -2), False))):
        cam.location = loc
        bpy.data.objects["фиксатор Ø6"].hide_render = not fx
        sc.render.filepath = out.replace(".png", "_%d.png" % i); bpy.ops.render.render(write_still=True)
    print("rendered")
