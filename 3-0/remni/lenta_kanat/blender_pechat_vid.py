# Вид деталей «как лежат на столе принтера»: blender -b --factory-startup -P blender_pechat_vid.py → img/p_*.png
import bpy, os, math, mathutils
H = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(H, "stl"); IMG = os.path.join(H, "img"); os.makedirs(IMG, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
def imp(n, c, loc, rz=0.0):
    bpy.ops.wm.stl_import(filepath=os.path.join(D, n + ".stl")); o = bpy.context.selected_objects[0]; o.name = n
    m = bpy.data.materials.new(n); m.diffuse_color = c; o.data.materials.append(m); o.location = loc; o.rotation_euler.z = rz; return o
imp("kanat_zvezdochka", (0.95, 0.8, 0.2, 1), (-30, 20, 0)); imp("kanat_rolik", (0.85, 0.85, 0.87, 1), (-5, 20, 0)); imp("kanat_telezhka", (0.1, 0.62, 0.2, 1), (15, 20, 0))
for i, n in enumerate(("kanat_lenta_m03", "kanat_lenta_0", "kanat_lenta_p03", "kanat_lenta_p06")): imp(n, (0.95, 0.35, 0.1, 1), (0, -8 - 13 * i, 0))
bpy.ops.mesh.primitive_plane_add(size=400, location=(0, 0, -0.01)); pl = bpy.context.object
m = bpy.data.materials.new("stol"); m.diffuse_color = (0.33, 0.35, 0.38, 1); pl.data.materials.append(m)
tg = bpy.data.objects.new("t", None); sc.collection.objects.link(tg)
cam = bpy.data.objects.new("c", bpy.data.cameras.new("c")); sc.collection.objects.link(cam); cam.data.clip_start = 1; cam.data.clip_end = 3000
cc = cam.constraints.new('TRACK_TO'); cc.target = tg; cc.track_axis = 'TRACK_NEGATIVE_Z'; cc.up_axis = 'UP_Y'; sc.camera = cam
sc.render.engine = 'BLENDER_WORKBENCH'; sh = sc.display.shading; sh.light = 'STUDIO'; sh.color_type = 'MATERIAL'; sh.show_cavity = True; sh.show_shadows = True
sc.world = bpy.data.worlds.new("w"); sc.world.color = (0.92, 0.93, 0.95); sc.render.resolution_x, sc.render.resolution_y = 1600, 1000
for name, loc, tl, lens in (("p_0_stol", (30, -150, 150), (0, -12, 0), 60), ("p_1_zvezdochka", (-12, -8, 26), (-30, 20, 9), 70), ("p_2_zvezd_sboku", (-30, -30, 13), (-30, 20, 10), 110),
                            ("p_3_telezhka", (30, 2, 16), (15, 20, 4), 75), ("p_4_konec_lenty", (-52, -30, 22), (-55, -8, 0), 85), ("p_5_seredina_metki", (0, -70, 60), (0, -27, 0), 150)):
    cam.location = loc; tg.location = tl; cam.data.lens = lens; sc.render.filepath = os.path.join(IMG, name + ".png"); bpy.ops.render.render(write_still=True)
print("ok")
