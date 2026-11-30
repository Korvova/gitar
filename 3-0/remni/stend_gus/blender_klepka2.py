# Сцена «клёпка ×2». blender -b -P blender_klepka2.py [-- out.png] → klepka2.blend
import bpy, os, math, sys, mathutils
H = os.path.dirname(os.path.abspath(__file__)); A = os.path.join(H, "asm_klepka2")
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene; sc.unit_settings.scale_length = 0.001; sc.unit_settings.length_unit = 'MILLIMETERS'
X_R, Z_M, R_D, LANE = 19.27, 14.0, 6.0, 11.25


def imp(n, name, c):
    bpy.ops.wm.stl_import(filepath=os.path.join(A, n + ".stl")); o = bpy.context.selected_objects[0]; o.name = name
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name); m.diffuse_color = c; o.data.materials.append(m); return o


def axis(o, x, y=0.0):
    o.data.transform(mathutils.Matrix.Translation((-x, -y, -Z_M))); o.location = (x, y, Z_M); return o


GR, BL, GN, BK, YL, WH, SV, RD, NV, TL = ((0.6, 0.62, 0.66, 1), (0.3, 0.55, 0.95, 1), (0.2, 0.75, 0.4, 1), (0.12, 0.12, 0.14, 1), (0.95, 0.8, 0.2, 1),
                                         (0.85, 0.85, 0.87, 1), (0.8, 0.8, 0.82, 1), (0.85, 0.3, 0.25, 1), (0.12, 0.12, 0.3, 1), (0.1, 0.62, 0.2, 1))
imp("osnova", "дно", GR)
k = imp("korob", "короб 52 на 2 ленты (общая стенка между лентами)", (0.75, 0.76, 0.8, 1))
rot = {}
for pre, x, lane in (("A", X_R, 1), ("B", -X_R, 2)):
    imp(pre + "_motor", "мотор %s (лента %d)" % ("А" if pre == "A" else "Б", lane), BK)
    g = axis(imp(pre + "_shest", "%s: ведущая шестерня ленты %d" % (pre, lane), YL), x)
    for n, nm, c in (("perehodnik", "переходник Ø22", BL), ("platforma", "платформа со штыком" + (" (длинный Ø4.2 в трубке, D-конец)" if pre == "B" else ""), GN),
                     ("vinty", "винты М2 × 6", SV), ("fiks", "фиксатор", RD)):
        o = imp("%s_%s" % (pre, n), "%s: %s" % (pre, nm), c); o.parent = g; o.matrix_parent_inverse = g.matrix_world.inverted()
    if pre == "A":
        o = imp("A_fiks_vint", "A: винт фиксатора", SV); o.parent = g; o.matrix_parent_inverse = g.matrix_world.inverted()
    rot[lane] = [g]
rot[1].append(axis(imp("svob1", "лента 1: свободный ролик (крутится на трубке)", WH), -X_R))
imp("trubka", "трубка неподвижная (квадратные концы в пазах стенок), внутри — штык Б", (0.95, 0.55, 0.15, 1))
rot[2].append(axis(imp("svob2", "лента 2: свободный ролик (на болте М2)", WH), X_R, LANE))
imp("bolt2", "болт М2 × 14 свободного ролика ленты 2", SV)
mov = {}
for lane in (1, 2):
    imp("remen%d" % lane, "ремень %d TPU 5 мм" % lane, NV)
    mov[lane] = [imp("gnezdo%d" % lane, "лента %d: выступ-гнездо" % lane, NV), imp("tel%d" % lane, "тележка %d" % lane, TL)]
for f in range(1, 241, 3):
    sc.frame_set(f)
    for lane, ph in ((1, 0.0), (2, 0.35)):
        s = 21.0 * math.sin(2 * math.pi * ((f - 1) / 120 + ph))
        for o in mov[lane]:
            o.location.x = s; o.keyframe_insert("location", index=0, frame=f)
        for o in rot[lane]:
            o.rotation_euler.y = s / R_D; o.keyframe_insert("rotation_euler", index=1, frame=f)
sc.frame_start, sc.frame_end = 1, 240; sc.frame_set(1)
tg = bpy.data.objects.new("ц", None); sc.collection.objects.link(tg); tg.location = (0, 0, 14)
cam = bpy.data.objects.new("Камера", bpy.data.cameras.new("Камера")); sc.collection.objects.link(cam); cam.location = (-60, -95, 75); cam.data.clip_start = 1
c = cam.constraints.new('TRACK_TO'); c.target = tg; c.track_axis = 'TRACK_NEGATIVE_Z'; c.up_axis = 'UP_Y'; sc.camera = cam
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(H, "klepka2.blend")); print("saved")
if "--" in sys.argv:
    out = sys.argv[sys.argv.index("--") + 1]
    sc.render.engine = 'BLENDER_WORKBENCH'; sh = sc.display.shading; sh.light = 'STUDIO'; sh.color_type = 'MATERIAL'; sh.show_cavity = True
    sc.world = bpy.data.worlds.new("w"); sc.world.color = (0.92, 0.93, 0.95); sc.render.resolution_x, sc.render.resolution_y = 1400, 900
    for i, (loc, tl, hide) in enumerate((((-60, -95, 75), (0, -5, 14), False), ((70, 85, 60), (0, 2, 16), False), ((-55, -80, 60), (-5, 0, 14), True))):
        k.hide_render = hide
        cam.location = loc; tg.location = tl; cam.data.lens = 40
        sc.render.filepath = out.replace(".png", "_%d.png" % i); bpy.ops.render.render(write_still=True)
    k.hide_render = False
    print("rendered")
