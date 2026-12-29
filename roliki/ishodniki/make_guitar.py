# blender -b ../gitar_voice_song/Song.blend -P src/make_guitar.py -- guitar.blend
# Собирает из сцены VOICE лёгкую гитару в метрах: дека+гриф, платформа, 4 тележки.
import bpy,sys
from mathutils import Matrix
out=sys.argv[-1]; sc=bpy.context.scene; sc.frame_set(1)
dg=bpy.context.evaluated_depsgraph_get()
skip=set()
def walk(c):
    if c.name.startswith('VOICE'):
        skip.update(c.all_objects)
    for k in c.children: walk(k)
walk(sc.collection)
base=next(o for o in sc.objects if o.name.startswith('ПЛАТФОРМА'))
S=Matrix.Scale(.001,4); inv=S@base.matrix_world.inverted()
groups={'g_deka':[],'g_plat':[],'g_t1':[],'g_t2':[],'g_t3':[],'g_t4':[]}
cart={'telezhka1':'g_t1','telezhka2':'g_t2','telezhka2_zerk':'g_t3','telezhka1_zerk':'g_t4'}
for o in list(sc.objects):
    if o in skip or o.hide_render or o.type not in('MESH','CURVE') or o.name in('Фон',): continue
    if any(m and m.name in('Деним','Глубокая тень','Хлопок уголь') for m in o.data.materials): continue
    e=o.evaluated_get(dg); me=bpy.data.meshes.new_from_object(e,depsgraph=dg)
    if not me or not me.polygons: continue
    onp=o.parent==base; g=cart.get(o.name,'g_plat' if onp else 'g_deka')
    M=e.matrix_world.copy()
    if g[2]=='t': M=base.matrix_world.copy()
    me.transform((inv if onp else S)@M)
    n=bpy.data.objects.new('x_'+o.name,me); groups[g].append(n)
    if max(v.co.length for v in me.vertices)>1.2: print('BIG',o.name); groups[g].pop()
new=bpy.data.collections.new('GUITAR')
for o in list(sc.objects): bpy.data.objects.remove(o)
for c in list(sc.collection.children): sc.collection.children.unlink(c)
sc.collection.children.link(new)
for g,l in groups.items():
    for n in l: new.objects.link(n)
    for o in bpy.context.selected_objects: o.select_set(False)
    for n in l: n.select_set(True)
    bpy.context.view_layer.objects.active=l[0]; bpy.ops.object.join(); l[0].name=g
    b=[v.co for v in l[0].data.vertices]; print('G',g,len(b),[tuple(round(f(v[i] for v in b),3) for f in(min,max)) for i in range(3)],len(l[0].data.materials))
root=bpy.data.objects.new('g_root',None); new.objects.link(root)
for g in groups:
    bpy.data.objects[g].parent=root if g in('g_deka','g_plat') else bpy.data.objects['g_plat']
bpy.data.orphans_purge(do_recursive=True)
bpy.ops.wm.save_as_mainfile(filepath=out,compress=True)
