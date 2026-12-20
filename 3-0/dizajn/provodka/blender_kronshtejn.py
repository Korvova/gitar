# Кронштейн мотора с круглыми отверстиями: было (салазки) и стало, и на месте в блоке. Запуск: blender -b --factory-startup -P blender_kronshtejn.py → kronshtejn/img/raw_*.png
import bpy, os, numpy as np
from mathutils import Vector
H = os.path.dirname(os.path.abspath(__file__)); Z = np.load(os.path.join(H, "..", "nakladki", "stl_blok2", "blok2.npz"), allow_pickle=False); IM = [str(x) for x in Z["imena"]]; OUT = os.path.join(H, "kronshtejn", "img")
for o in list(bpy.data.objects): bpy.data.objects.remove(o, do_unlink=True)
sc = bpy.context.scene; D = {}
for n in ("salazki_A", "osnovanie", "motor_A", "perehodnik_A", "shtyk_platforma_A", "zvezdochka1", "vinty_salazok_A", "stolbik_zad1", "stolbik_zad2", "rolik1", "rolik2", "knopka1", "knopka2"):
    i = IM.index(n); me = bpy.data.meshes.new(n); me.from_pydata(Z["v%d" % i].astype(float).tolist(), [], Z["f%d" % i].tolist()); me.update(); o = bpy.data.objects.new(n, me); sc.collection.objects.link(o)
    o.color = (*((0.95, 0.12, 0.05) if n.startswith("vint") else tuple(float(c) for c in Z["cvet"][i][:3])), 1); D[n] = o
bpy.ops.wm.stl_import(filepath=os.path.join(H, "kronshtejn", "kronshtejn_motora.stl")); k = bpy.context.selected_objects[0]; k.location = (20.2, 0, 0); k.color = (0.16, 0.55, 0.62, 1); D["kr"] = k
tg = bpy.data.objects.new("c", None); sc.collection.objects.link(tg); cam = bpy.data.objects.new("k", bpy.data.cameras.new("k")); sc.collection.objects.link(cam); sc.camera = cam
cam.data.type = 'ORTHO'; cam.data.clip_end = 3000; t = cam.constraints.new('TRACK_TO'); t.target = tg; t.track_axis = 'TRACK_NEGATIVE_Z'; t.up_axis = 'UP_Y'
w = bpy.data.worlds.new("w"); w.color = (0.62, 0.64, 0.68); sc.world = w; sc.render.engine = 'BLENDER_WORKBENCH'; sh = sc.display.shading; sh.light = 'STUDIO'; sh.color_type = 'OBJECT'; sh.show_cavity = True; sh.show_object_outline = True; sc.view_settings.view_transform = 'Standard'
def kadr(n, vid, loc, cel, mash, r):
    sc.render.resolution_x, sc.render.resolution_y = r
    for q, o in D.items(): o.hide_render = q not in vid; o.location.z = 11.0 if q == "vinty_salazok_A" else 0.0
    tg.location = cel; cam.location = Vector(cel) + Vector(loc); cam.data.ortho_scale = mash; bpy.context.view_layer.update(); sc.render.filepath = os.path.join(OUT, n + ".png"); bpy.ops.render.render(write_still=True)
kadr("raw_bylo", ("salazki_A",), (70, -120, 90), (20.2, -40, 11), 44, (700, 560)); kadr("raw_stalo", ("kr",), (70, -120, 90), (20.2, -40, 11), 44, (700, 560))
kadr("raw_mesto", [q for q in D if q != "salazki_A"], (90, -120, 95), (4, -18, 8), 108, (1400, 800)); print("СНЯТО")
