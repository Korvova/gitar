import bpy, os, sys
H = os.path.dirname(os.path.abspath(__file__)); A = os.path.join(H, "asm_zazhim")
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene; sc.unit_settings.scale_length = 0.001; sc.unit_settings.length_unit = 'MILLIMETERS'
for n, nm, c in (("baraban_vint", "барабан Ø9: толстая юбка у мотора + винт М2 × 2.5 без шляпки", (0.95, 0.8, 0.2, 1)), ("shtyk_vint", "штык (закрывает кармашек)", (0.2, 0.75, 0.4, 1)),
                 ("tros_vint", "трос PE 0.4", (1.0, 0.4, 0.1, 1)), ("grub_vint", "установочный винт М2 × 2.5 (DIN 916)", (0.3, 0.3, 0.33, 1))):
    bpy.ops.wm.stl_import(filepath=os.path.join(A, n + ".stl")); o = bpy.context.selected_objects[0]; o.name = nm
    m = bpy.data.materials.new(nm); m.diffuse_color = c; o.data.materials.append(m)
tg = bpy.data.objects.new("ц", None); sc.collection.objects.link(tg); tg.location = (2.5, 0, 0.5)
cam = bpy.data.objects.new("Камера", bpy.data.cameras.new("Камера")); sc.collection.objects.link(cam); cam.data.clip_start = 0.3; cam.data.lens = 55
c = cam.constraints.new('TRACK_TO'); c.target = tg; c.track_axis = 'TRACK_NEGATIVE_Z'; c.up_axis = 'UP_Y'; sc.camera = cam
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(H, "baraban_vint.blend")); print("saved")
out = sys.argv[sys.argv.index("--") + 1]
sc.render.engine = 'BLENDER_WORKBENCH'; sh = sc.display.shading; sh.light = 'STUDIO'; sh.color_type = 'MATERIAL'; sh.show_cavity = True
sc.world = bpy.data.worlds.new("w"); sc.world.color = (0.92, 0.93, 0.95); sc.render.resolution_x, sc.render.resolution_y = 1400, 1000
for i, (loc, hide) in enumerate((((18, -8, 2), False), ((14, 9, -6), False))):
    cam.location = loc; bpy.data.objects["штык (закрывает кармашек)"].hide_render = hide
    sc.render.filepath = out.replace(".png", "_%d.png" % i); bpy.ops.render.render(write_still=True)
print("rendered")
