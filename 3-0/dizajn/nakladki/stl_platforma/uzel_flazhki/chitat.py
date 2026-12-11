
import bpy, sys, numpy as np
a = sys.argv[sys.argv.index("--") + 1:]; out = a[0]; xs = [float(s) for s in a[1:]]
sc = bpy.context.scene
tel = [o for o in sc.objects if o.type == 'MESH' and o.data.name == "m_tel"][0]
tel.animation_data_clear()                       # в сцене тележка анимирована — ключи убрать, ставить руками
for xc in xs:
    tel.location.x = xc; bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); dg.update()
    arr = {}; dn = []
    for ob in sc.objects:
        if ob.type != 'MESH' or not ob.visible_get(): continue
        e = ob.evaluated_get(dg); me = e.to_mesh(); me.calc_loop_triangles()
        v = np.array([e.matrix_world @ p.co for p in me.vertices]); f = np.array([t.vertices[:] for t in me.loop_triangles]); e.to_mesh_clear()
        if not len(v): continue
        i = len(dn); arr["v%d" % i] = v; arr["f%d" % i] = f; dn.append(ob.data.name)
    arr["data"] = np.array(dn); np.savez_compressed(out.replace(".npz", "_x%+.0f.npz" % xc), **arr)
    print("снято: тележка x = %+.2f, объектов %d" % (tel.matrix_world.translation.x, len(dn)))
