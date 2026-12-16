# -*- coding: utf-8 -*-
# КАРТИНКА УЗЛА ШЕСТИ СТРУН (правая рука): собирает его из готовых STL — шесть модулей-картриджей на общем основании, площадка под ESP32. Места деталей — из 2-0/gitara_struny.py.
# Запуск из корня репозитория: blender -b --factory-startup -P tools/struny_kartinka.py -- 2-0/Print/Print wiki/img/struny_uzel.png
import bpy, sys, math, os, struct
from mathutils import Vector, Matrix
D, VYH = sys.argv[sys.argv.index("--") + 1:][:2]
for o in list(bpy.data.objects): bpy.data.objects.remove(o, do_unlink=True)
sc = bpy.context.scene; kesh = {}
def stl(n):
    if n not in kesh:
        b = open(os.path.join(D, n + ".stl"), "rb").read(); k = struct.unpack("<I", b[80:84])[0]; V, F, nom = [], [], {}
        for i in range(k):
            q = struct.unpack("<12fH", b[84 + 50 * i:134 + 50 * i]); f = []
            for j in range(3):
                p = tuple(round(c, 4) for c in q[3 + 3 * j:6 + 3 * j])
                if p not in nom: nom[p] = len(V); V.append(p)
                f.append(nom[p])
            if len(set(f)) == 3: F.append(f)
        me = bpy.data.meshes.new(n); me.from_pydata(V, [], F); me.update(); kesh[n] = me
    return kesh[n]
def det(n, xyz, cv, rz=0.0): o = bpy.data.objects.new(n, stl(n)); sc.collection.objects.link(o); o.matrix_world = Matrix.Translation(xyz) @ Matrix.Rotation(rz, 4, 'Z'); o.color = (*cv, 1); return o
def kub(n, a, b, cv): bpy.ops.mesh.primitive_cube_add(size=1); o = bpy.context.object; o.name = n; o.location = [(a[i] + b[i]) / 2 for i in range(3)]; o.scale = [b[i] - a[i] for i in range(3)]; o.color = (*cv, 1)
det("gst_baza6", (0, 0, 0), (0.20, 0.21, 0.24)); det("gst_elektro", (0, -84, 0), (0.20, 0.21, 0.24)); kub("ESP32 (условно)", (-28, -158, 9.2), (28, -100, 11), (0.05, 0.35, 0.16)); kub("чип", (-9, -140, 11), (9, -115, 14), (0.55, 0.56, 0.60))
for x in (-45, 45):
    for y in (-88, 88): det("gst_stoyka", (x, y, -12), (0.35, 0.36, 0.40))
CV = {"08": (0.95, 0.42, 0.12), "06": (0.98, 0.72, 0.22), "07": (0.20, 0.55, 0.85)}                       # три жёсткости пружин — три цвета
for i, zh in enumerate(("08", "06", "07", "08", "06", "07")):
    x = -30.0 + 12.0 * i; det("gst_modul", (x, 0, 10), (0.62, 0.63, 0.67)); det("gst_palka" + zh, (x, -50, 19), CV[zh]); det("gst_skoba", (x, 0, 19), (0.80, 0.16, 0.14))
TEN = False; R = 3000.0; me = bpy.data.meshes.new("стол"); me.from_pydata([(-R, -R, -12.05), (R, -R, -12.05), (R, R, -12.05), (-R, R, -12.05)], [], [(0, 1, 2, 3)]); o = bpy.data.objects.new("стол", me); sc.collection.objects.link(o); o.color = (1.6, 1.61, 1.64, 1)
cd = bpy.data.cameras.new("k"); cd.type = 'ORTHO'; cd.ortho_scale = 352; cd.clip_start = 1.0; cd.clip_end = 5000; cam = bpy.data.objects.new("k", cd); sc.collection.objects.link(cam); sc.camera = cam; az, el = math.radians(-118), math.radians(44); v = Vector((math.cos(el) * math.cos(az), math.cos(el) * math.sin(az), math.sin(el))); cam.location = Vector((0, -39, 2)) + v * 1500; cam.rotation_euler = (-v).to_track_quat('-Z', 'Y').to_euler()
sc.render.engine = 'BLENDER_WORKBENCH'; sh = sc.display.shading; sh.light = 'STUDIO'; sh.color_type = 'OBJECT'; sh.show_cavity = True; sh.cavity_type = 'SCREEN'; sh.show_object_outline = True; sh.object_outline_color = (0.08, 0.08, 0.10); sh.show_shadows = TEN; sh.shadow_intensity = 0.2
sc.display.light_direction = (0.35, 0.35, 0.87); sc.display.render_aa = '16'; sc.view_settings.view_transform = 'Standard'; sc.view_settings.exposure = 0.45; r = sc.render; r.resolution_x, r.resolution_y, r.resolution_percentage = 1600, 1000, 100; r.image_settings.file_format = 'PNG'; r.image_settings.color_mode = 'RGB'; r.dither_intensity = 0.0; r.filepath = os.path.abspath(VYH); bpy.ops.render.render(write_still=True)
