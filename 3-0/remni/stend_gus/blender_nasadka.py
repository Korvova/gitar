# Демо насадки: слева — по шагам (разнесено), справа — собрано. blender -b -P blender_nasadka.py [-- out.png] → nasadka_demo.blend
import bpy, os, sys, math
H = os.path.dirname(os.path.abspath(__file__)); A = os.path.join(H, "asm_nasadka")
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene; sc.unit_settings.scale_length = 0.001; sc.unit_settings.length_unit = 'MILLIMETERS'
COL = {"rotor": (0.12, 0.12, 0.14, 1), "shajba": (0.3, 0.55, 0.95, 1), "vint": (0.8, 0.8, 0.82, 1), "shesternya": (0.95, 0.8, 0.2, 1), "platforma": (0.2, 0.75, 0.4, 1)}
NAMES = {"rotor": "ротор GB1806 (торец, 4 × М2 на Ø6)", "shajba": "переходник Ø22 × 5 (расширяет дырки)", "vint": "винт М2 × 6",
         "shesternya": "ведущая шестерня с квадратным пазом 4.9", "platforma": "платформа с квадратным штыком 4.6 × 4.6"}


def imp(f, kind, dx, dz):
    bpy.ops.wm.stl_import(filepath=os.path.join(A, f + ".stl")); o = bpy.context.selected_objects[0]
    o.name = NAMES[kind]; o.location = (dx, 0, dz)
    m = bpy.data.materials.get(kind) or bpy.data.materials.new(kind); m.diffuse_color = COL[kind]; o.data.materials.append(m)
    return o


def label(txt, x, z):
    bpy.ops.object.text_add(location=(x, -14, z), rotation=(math.radians(90), 0, 0)); t = bpy.context.object
    t.data.body = txt; t.data.size = 1.6; t.data.align_x = 'LEFT'
    m = bpy.data.materials.new("txt"); m.diffuse_color = (1, 1, 1, 1); t.data.materials.append(m)


for dx, ex in ((-16, 1), (16, 0)):          # разнесено / собрано
    imp("rotor", "rotor", dx, 0)
    imp("perehodnik", "shajba", dx, 3 * ex)
    for i in range(4): imp("vint3a_%d" % i, "vint", dx, 10 * ex)
    imp("platforma", "platforma", dx, 15 * ex)
    for i in range(4): imp("vint3b_%d" % i, "vint", dx, 26 * ex)
    imp("shesternya3", "shesternya", dx, 32 * ex)
g = imp("shesternya3", "shesternya", 46, 38); g.rotation_euler.x = math.radians(180); g.name = "шестерня снизу: квадратный паз"
label("1. переходник Ø22: 4 винта М2 x 6 в ротор", -78, 4)
label("2. платформа Ø22 с квадратным штыком 4.6 x 4.6", -78, 18)
label("   на 4 винта М2 x 6 по расширенным дыркам", -78, 15)
label("3. шестерня с квадратным пазом надевается", -78, 40)
label("собрано", 10, -9)
label("шестерня снизу", 36, 46)
tg = bpy.data.objects.new("ц", None); sc.collection.objects.link(tg); tg.location = (-8, 0, 16)
cam = bpy.data.objects.new("Камера", bpy.data.cameras.new("Камера")); sc.collection.objects.link(cam)
cam.location = (-8, -125, 48); cam.data.clip_start = 1; cam.data.lens = 30
k = cam.constraints.new('TRACK_TO'); k.target = tg; k.track_axis = 'TRACK_NEGATIVE_Z'; k.up_axis = 'UP_Y'; sc.camera = cam
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(H, "nasadka_demo.blend")); print("saved")
if "--" in sys.argv:
    out = sys.argv[sys.argv.index("--") + 1]
    sc.render.engine = 'BLENDER_WORKBENCH'; sh = sc.display.shading; sh.light = 'STUDIO'; sh.color_type = 'MATERIAL'; sh.show_cavity = True
    sc.world = bpy.data.worlds.new("w"); sc.world.color = (0.25, 0.26, 0.28); sc.render.resolution_x, sc.render.resolution_y = 1500, 900
    sc.render.filepath = out; bpy.ops.render.render(write_still=True); print("rendered")
