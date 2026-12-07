# Вид деталей «как лежат на столе принтера»: blender -b --factory-startup -P blender_pechat_vid.py → img/p_*.png
import bpy, os, math, mathutils
H = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(H, "stl"); IMG = os.path.join(H, "img"); os.makedirs(IMG, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
def imp(n, c, loc, rz=0.0):
    bpy.ops.wm.stl_import(filepath=os.path.join(D, n + ".stl")); o = bpy.context.selected_objects[0]; o.name = n
    m = bpy.data.materials.new(n); m.diffuse_color = c; o.data.materials.append(m); o.location = loc; o.rotation_euler.z = rz; return o
imp("kanat_platforma", (0.95, 0.8, 0.2, 1), (-38, 20, 0)); imp("kanat_venec", (0.55, 0.8, 0.25, 1), (-17, 20, 0)); imp("kanat_rolik", (0.85, 0.85, 0.87, 1), (-2, 20, 0)); imp("kanat_telezhka", (0.1, 0.62, 0.2, 1), (15, 20, 0)); imp("kanat_stolbik", (0.75, 0.6, 0.38, 1), (32, 20, 0))
vz = imp("kanat_venec", (0.55, 0.8, 0.25, 1), (-17, 5, 3.3)); vz.rotation_euler.x = math.pi; vz.hide_render = True   # венец, перевёрнутый гнездом вверх — только для видов p_7, p_8
for i, n in enumerate(("kanat_lenta_m03", "kanat_lenta_0", "kanat_lenta_p03", "kanat_lenta_p06")): imp(n, (0.95, 0.35, 0.1, 1), (0, -8 - 13 * i, 0))
bpy.ops.mesh.primitive_plane_add(size=400, location=(0, 0, -0.01)); pl = bpy.context.object
m = bpy.data.materials.new("stol"); m.diffuse_color = (0.33, 0.35, 0.38, 1); pl.data.materials.append(m)
tg = bpy.data.objects.new("t", None); sc.collection.objects.link(tg)
cam = bpy.data.objects.new("c", bpy.data.cameras.new("c")); sc.collection.objects.link(cam); cam.data.clip_start = 1; cam.data.clip_end = 3000
cc = cam.constraints.new('TRACK_TO'); cc.target = tg; cc.track_axis = 'TRACK_NEGATIVE_Z'; cc.up_axis = 'UP_Y'; sc.camera = cam
sc.render.engine = 'BLENDER_WORKBENCH'; sh = sc.display.shading; sh.light = 'STUDIO'; sh.color_type = 'MATERIAL'; sh.show_cavity = True; sh.show_shadows = True
sc.world = bpy.data.worlds.new("w"); sc.world.color = (0.92, 0.93, 0.95); sc.render.resolution_x, sc.render.resolution_y = 1600, 1000
for name, loc, tl, lens in (("p_0_stol", (30, -150, 150), (0, -12, 0), 60), ("p_1_platforma_venec", (-27, -22, 30), (-28, 20, 5), 85), ("p_2_venec", (-17, 3, 9), (-17, 20, 1.6), 110), ("p_6_venec_snizu", (-12, 8, -9), (-17, 20, 1.5), 90),
                            ("p_7_sostavnaya", (-30, -36, 40), (-30, 14, 3), 50), ("p_8_venec_gnezdo", (-17, -13, 22), (-17, 5, 1.5), 65),
                            ("p_3_telezhka", (30, 2, 16), (15, 20, 4), 75), ("p_4_konec_lenty", (-52, -30, 22), (-55, -8, 0), 85), ("p_5_seredina_metki", (0, -70, 60), (0, -27, 0), 150)):
    vz.hide_render = name not in ("p_7_sostavnaya", "p_8_venec_gnezdo"); cam.location = loc; tg.location = tl; cam.data.lens = lens; sc.render.filepath = os.path.join(IMG, name + ".png"); bpy.ops.render.render(write_still=True)
print("ok")
