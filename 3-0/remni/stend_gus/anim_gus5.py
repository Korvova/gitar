# Анимация стенда гусеницы v5 (пластина-вилка 1.5 мм на низких направляющих): blender -b -P anim_gus5.py → stend_gus5_anim.blend
# Тележка ходит ±21; кольцо ремня собрано из звеньев (спинка + зубья), на каждом кадре скрипт считает путь ремня
# через ролики и через пряжку в текущем положении тележки; кусок ремня в пряжке стоит на месте относительно тележки.
import bpy, math, os
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene; sc.unit_settings.scale_length = 0.001; sc.unit_settings.length_unit = 'MILLIMETERS'
HERE = r"C:\App\gitar\3-0\remni\stend_gus"
# --- размеры (как в stend_gus.py) ---
P = 2.659; R_D = 12 * P / (2 * math.pi); N = 43; LOOP = N * P; X_R = (LOOP - 2 * math.pi * R_D) / 4
Z_M = 14.0; Z_TOP = Z_M + R_D; TB, H, WT, W = 0.9, 0.7, 0.9, 3.0
FX4, ZF4, N4 = 1.6, 19.98 + 0.3 + 1.5, 45                 # верх язычка вилки 21.78, кольцо 45 зубьев
S = 21.0


def mat(n, c):
    m = bpy.data.materials.new(n); m.diffuse_color = c; return m


def imp(f, name, c):
    bpy.ops.wm.stl_import(filepath=os.path.join(HERE, "asm", f + ".stl"))
    o = bpy.context.selected_objects[0]; o.name = name; o.data.materials.append(mat(name, c)); return o


def recenter(o, x, z):                                  # ось вращения ролика — в его центре
    o.data.transform(__import__("mathutils").Matrix.Translation((-x, 0, -z))); o.location = (x, 0, z)


for f, n, c in (("osnova_srez", "дно (стакан кнопки срезан)", (0.65, 0.65, 0.68, 1)), ("motor", "мотор GB1806 лёжа", (0.08, 0.08, 0.09, 1)),
                ("relsy5", "направляющие: полки + козырьки (упор −x заодно)", (0.6, 0.25, 0.65, 1)), ("zaglushka5", "заглушка-упор +x (ставится после вилки)", (0.85, 0.5, 0.9, 1)),
                ("nat_trubka", "трубка натяжного", (0.45, 0.65, 0.85, 1))):
    imp(f, n, c)
ved = imp("ved", "ведущий ролик Ø10 (на роторе)", (0.95, 0.95, 0.97, 1)); recenter(ved, X_R, Z_M)
svob = imp("svob", "свободный ролик Ø10", (0.55, 0.55, 0.6, 1)); recenter(svob, -X_R, Z_M)
nat = imp("nat_rolik", "натяжной ролик", (0.1, 0.75, 0.2, 1)); recenter(nat, -10.0, Z_M - R_D - TB - 3.0)
cart = bpy.data.objects.new("тележка-вилка", None); sc.collection.objects.link(cart)
imp("vilka6", "тележка: вилка 1.5 + накладка 16 под палец со стенками", (0.95, 0.8, 0.15, 1)).parent = cart


def path_pts(xc):
    """путь по внутренней стороне ремня (по корням зубьев), обход по часовой (вид с +y), от центра верха пряжки"""
    zt = ZF4 + H; xl, xr = xc - FX4 - H, xc + FX4 + H
    pts = [(xc, zt), (xr, zt), (xr, Z_TOP), (X_R, Z_TOP)]
    for k in range(1, 37):
        a = math.pi / 2 - math.pi * k / 36; pts.append((X_R + R_D * math.cos(a), Z_M + R_D * math.sin(a)))
    pts.append((-X_R, Z_M - R_D))
    for k in range(1, 37):
        a = -math.pi / 2 - math.pi * k / 36; pts.append((-X_R + R_D * math.cos(a), Z_M + R_D * math.sin(a)))
    pts += [(xl, Z_TOP), (xl, zt), (xc, zt)]
    return pts


def sample(pts, u):                                     # точка, направление на длине u
    for (x0, z0), (x1, z1) in zip(pts[:-1], pts[1:]):
        L = math.hypot(x1 - x0, z1 - z0)
        if u <= L or (x1, z1) == pts[-1]:
            t = min(u / L, 1.0) if L else 0
            return (x0 + (x1 - x0) * t, z0 + (z1 - z0) * t), ((x1 - x0) / L, (z1 - z0) / L)
        u -= L
    return pts[-1], (1, 0)


def plen(pts):
    return sum(math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(pts[:-1], pts[1:]))


M_B = mat("ремень-кольцо 45 зубьев", (0.2, 0.3, 0.9, 1))
def box_mesh(n, dx, dy, dz, ox, oz):
    v = [(ox + sx * dx / 2, sy * dy / 2, oz + sz * dz / 2) for sz in (-1, 1) for sy in (-1, 1) for sx in (-1, 1)]
    me = bpy.data.meshes.new(n); me.from_pydata(v, [], [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]); me.update(); return me
SEG = 1.0
L_belt = plen(path_pts(0))
n_seg = int(L_belt / SEG)
me_back = box_mesh("спинка", SEG + 0.15, W, TB, 0, TB / 2)            # над внутренней линией (наружу = +z локально)
me_tooth = box_mesh("зуб", WT, W, H, 0, -H / 2)                        # под внутренней линией
links = []
for i in range(n_seg):
    o = bpy.data.objects.new("ремень: звено", me_back); sc.collection.objects.link(o); o.data.materials.append(M_B) if not me_back.materials else None
    links.append((o, (i + 0.5) * L_belt / n_seg))
for i in range(N4):
    o = bpy.data.objects.new("ремень: зуб", me_tooth); sc.collection.objects.link(o)
    links.append((o, (i + 0.5) * L_belt / N4))
me_tooth.materials.append(M_B)
F = 120
for f in range(1, F + 2, 2):
    xc = S * math.sin(2 * math.pi * (f - 1) / F)
    pts = path_pts(xc); k = plen(pts) / L_belt
    for o, u in links:
        (x, z), (dx, dz) = sample(pts, u * k)
        o.location = (x, 0, z); o.rotation_euler = (0, -math.atan2(dz, dx), 0)
        o.keyframe_insert("location", frame=f); o.keyframe_insert("rotation_euler", frame=f)
    cart.location.x = xc; cart.keyframe_insert("location", index=0, frame=f)
    ved.rotation_euler.y = xc / R_D; ved.keyframe_insert("rotation_euler", index=1, frame=f)
    svob.rotation_euler.y = xc / R_D; svob.keyframe_insert("rotation_euler", index=1, frame=f)
sc.frame_start, sc.frame_end = 1, F; sc.frame_set(1)
for scr in bpy.data.screens:
    for ar in scr.areas:
        for sp in ar.spaces:
            if sp.type == 'VIEW_3D':
                sp.shading.type = 'SOLID'; sp.shading.color_type = 'MATERIAL'; sp.clip_start = 0.5; sp.clip_end = 2000
                r3 = sp.region_3d; r3.view_location = (0, 0, 16); r3.view_distance = 95; r3.view_rotation = (0.70, 0.71, 0.02, 0.02)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, "stend_gus5_anim.blend")); print("saved", n_seg, "звеньев")
