# Блок из двух тележек со стоячими моторами, два этажа лент, и его зеркальный блок (blok_stoja.py → asm/b1_*.stl, asm/b2_*.stl): неподвижная сцена «посмотреть».
# blender -b --factory-startup -P blender_blok_stoja.py [-- render]  →  lenta_kanat_blok_stoja.blend (+ img/b_*.png)
# Оси: x — поперёк грифа (52 мм), y — вдоль грифа. Тележки стоят в разных местах хода.
import bpy, os, sys, math, mathutils
H = os.path.dirname(os.path.abspath(__file__)); A = os.path.join(H, "asm"); IMG = os.path.join(H, "img"); os.makedirs(IMG, exist_ok=True)
ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene


def imp(n, name, c):
    bpy.ops.wm.stl_import(filepath=os.path.join(A, n + ".stl")); o = bpy.context.selected_objects[0]; o.name = name; o.data.name = n
    m = bpy.data.materials.new(name); m.diffuse_color = c; o.data.materials.append(m); return o


kr, dk, tel, pol = {}, {}, {}, {}
for b, bn in (("1", "блок 1"), ("2", "блок 2 (зеркальный)")):
    pol[b] = imp("b%s_pol" % b, "ПОЛ, " + bn + ": штыри нижних роликов, опоры палубы, паз под шип дальней тележки", (0.6, 0.62, 0.66, 1))
    dk[b] = imp("b%s_paluba" % b, "ПАЛУБА, " + bn + ": над нижней лентой; по ней едет ближняя тележка, на ней штыри верхних роликов", (0.45, 0.5, 0.6, 1))
    kr[b] = imp("b%s_kronshtejn" % b, "КРОНШТЕЙН-НАВЕС, " + bn + ": оба мотора привинчены статорами сверху; спереди щиток между роторами и пальцами", (0.85, 0.55, 0.25, 1))
    for q, et, gde in (("up", "верхний этаж", "ближняя"), ("lo", "нижний этаж", "дальняя")):
        s = "b%s_%s_" % (b, q); t = ", " + bn + ", " + et
        imp(s + "motor", "мотор GB1806" + t + " — стоит, ротором вниз", (0.12, 0.12, 0.14, 1))
        imp(s + "perehodnik", "переходник Ø22" + t, (0.3, 0.55, 0.95, 1))
        imp(s + "platforma", "платформа со штыком" + t + (": короткий штык" if q == "up" else ": длинная шейка до нижней ленты"), (0.95, 0.8, 0.2, 1))
        imp(s + "venec", "зубчатый венец" + t + " — тот же, 8 зубьев", (0.55, 0.8, 0.25, 1))
        imp(s + "vinty", "винты привода" + t, (0.8, 0.8, 0.82, 1))
        imp(s + "roliki", "угловые ролики" + t + " — у краёв грифа, на штырях", (0.85, 0.85, 0.87, 1))
        imp(s + "lenta", "ЛЕНТА НА РЕБРЕ" + t + ": петля-треугольник, рабочая ветвь поперёк грифа", (0.95, 0.35, 0.1, 1) if q == "up" else (0.8, 0.45, 0.75, 1))
        imp(s + "flagA", "флажок конца А ленты" + t + " (тонкий), смотрит вверх", (0.95, 0.5, 0.1, 1))
        imp(s + "flagB", "флажок конца Б ленты" + t + " с колышком — колышек в гнезде тележки", (0.75, 0.22, 0.3, 1))
        tel[b + q] = imp(s + "tel", "ТЕЛЕЖКА " + gde + t + ": брусок снаружи от ленты, сверху площадка под палец; ездит поперёк грифа", (0.1, 0.62, 0.2, 1))
        imp(s + "vint", "винт М2 × 6 потай" + t + ": сбоку сквозь брусок тележки в колышек и оба флажка", (0.8, 0.8, 0.82, 1))

tg = bpy.data.objects.new("цель камеры", None); sc.collection.objects.link(tg); tg.location = (0, 50, 10); tg.hide_viewport = True
cam = bpy.data.objects.new("Камера", bpy.data.cameras.new("Камера")); sc.collection.objects.link(cam); cam.location = (130, -50, 110); cam.data.clip_start = 1; cam.data.clip_end = 3000
cc = cam.constraints.new('TRACK_TO'); cc.target = tg; cc.track_axis = 'TRACK_NEGATIVE_Z'; cc.up_axis = 'UP_Y'; sc.camera = cam
sc.render.engine = 'BLENDER_WORKBENCH'; sh = sc.display.shading; sh.light = 'STUDIO'; sh.color_type = 'MATERIAL'; sh.show_cavity = True
sc.world = bpy.data.worlds.new("w"); sc.world.color = (0.92, 0.93, 0.95); sc.render.resolution_x, sc.render.resolution_y = 1600, 1000
for scr in bpy.data.screens:
    for ar in scr.areas:
        if ar.type != 'VIEW_3D': continue
        sp = ar.spaces[0]; sp.shading.type = 'SOLID'; sp.shading.color_type = 'MATERIAL'; sp.shading.show_cavity = True
        sp.clip_start, sp.clip_end = 1.0, 3000.0; sp.overlay.show_floor = False; sp.overlay.show_axis_x = sp.overlay.show_axis_y = False
        r3 = sp.region_3d; r3.view_perspective = 'PERSP'; r3.view_location = (0, 50, 12); r3.view_distance = 230
        r3.view_rotation = mathutils.Euler((math.radians(58), 0, math.radians(60))).to_quaternion()
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(H, "lenta_kanat_blok_stoja.blend")); print("saved")
if "render" in ARGS:
    shots = (("b_0_obshij", (150, -40, 120), (0, 50, 10), 50, ()),
             ("b_1_sverhu", (0.1, 50, 330), (0, 50, 0), 85, ()),
             ("b_2_bez_kronshtejnov", (130, -30, 100), (0, 46, 12), 50, (kr["1"], kr["2"])),
             ("b_3_telezhki_blok1", (75, 70, 55), (0, 30, 12), 60, ()),
             ("b_4_nizhnij_etazh", (55, 75, 110), (0, 20, 3), 55, (kr["1"], dk["1"], tel["1up"])),
             ("b_5_sboku", (260, 50, 22), (0, 50, 22), 85, ()),
             ("b_6_uzel_blizhnej", (-2, 62, 34), (-21, 21, 15), 100, (tel["1up"],)),
             ("b_7_verhnij_etazh", (40, -70, 90), (0, 10, 10), 55, (kr["1"],)))
    for name, loc, tl_, lens, hide in shots:
        for o in hide: o.hide_render = True
        cam.location = loc; tg.location = tl_; cam.data.lens = lens; sc.render.filepath = os.path.join(IMG, name + ".png"); bpy.ops.render.render(write_still=True)
        for o in hide: o.hide_render = False
    print("rendered")
