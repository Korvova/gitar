# blender -b ../gitar_voice_song/Song.blend -P src/ins.py -- ФИЛЬМ КОЖА РУКАВ КАМЕРА кадр0 число первый_номер [ширина]
# крупный план рук настоящего музыканта из сцены VOICE: тележки едут под пальцы
import bpy,sys; from pathlib import Path; from mathutils import Vector as V, Quaternion
a=sys.argv[sys.argv.index('--')+1:]; R=Path(__file__).resolve().parent.parent
film,skin,sl,cm,f0,n,k0=a[0],a[1],a[2],a[3],float(a[4]),int(a[5]),int(a[6]); w=int(a[7]) if len(a)>7 else 1280
hx=lambda c:(*[(int(c[i:i+2],16)/255)**2.2 for i in(0,2,4)],1); sc=bpy.context.scene
def col(n,c,r=None):
    for m in bpy.data.materials:
        if m.name.startswith(n) and m.node_tree and m.node_tree.nodes.get('Principled BSDF'): m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=c
col('Кисть',hx(skin)); col('Ногти',tuple(min(1,x*1.15) for x in hx(skin)))
for n_ in('Хлопок','Рибана','Манжета'): col(n_,hx(sl))
for n_ in('Капюшон','Ворот','Ворот.001','Фон'):
    o=bpy.data.objects.get(n_)
    if o: o.hide_render=True
c=sc.camera; c.animation_data_clear(); c.data.type='PERSP'
CAM={'left':((150,60,330),(0,225,12),50),'wide':((60,440,760),(6,440,0),40),'right':((230,560,330),(0,660,30),50),'front':((-30,-60,250),(0,250,10),42)}
l,t,f=CAM[cm]; c.location=l; z=(V(l)-V(t)).normalized(); up=V((1,0,0)); x=up.cross(z).normalized(); from mathutils import Matrix
c.rotation_mode='QUATERNION'; c.rotation_quaternion=Matrix([x,z.cross(x),z]).transposed().to_quaternion(); c.data.lens=f
sc.render.resolution_x=w; sc.render.resolution_y=w*9//16; sc.eevee.taa_render_samples=12
sc.render.image_settings.file_format='JPEG'; sc.render.image_settings.quality=93
L=bpy.data.lights.new('kk','SUN'); L.energy=2.2; o=bpy.data.objects.new('kk',L); sc.collection.objects.link(o); o.rotation_euler=(.35,.5,0)
pr=n<0; out=R/('proba' if pr else 'kadry')/film; out.mkdir(parents=True,exist_ok=True)
for i in ([0,-n//2] if pr else range(n)):
    p=out/('%04d.jpg'%(k0+i))
    if not pr and p.exists(): continue
    fr=f0+i; sc.frame_set(int(fr),subframe=fr-int(fr)); sc.render.filepath=str(p); bpy.ops.render.render(write_still=True)
