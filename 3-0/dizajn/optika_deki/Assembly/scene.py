"""blender -b --factory-startup -P Assembly/scene.py"""
import bpy,sys,json,os,mathutils as mu
from pathlib import Path
p=Path(__file__).resolve().parent
sys.path.insert(0,str(p))
from motion import *
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene;s.name='Дека • корпус и свет'
s.unit_settings.system='METRIC';s.unit_settings.scale_length=.001;s.unit_settings.length_unit='MILLIMETERS'
s.render.engine='CYCLES';s.cycles.samples=12;s.render.fps=24
s.render.resolution_x=1440;s.render.resolution_y=810;s.render.resolution_percentage=100
s.render.filepath='//frames/'
s.world=bpy.data.worlds.new('Studio');s.world.use_nodes=True
bg=s.world.node_tree.nodes.get('Background');bg.inputs[0].default_value=(.72,.82,1,1)
def color(h):return tuple((a/255)**2.2 for a in bytes.fromhex(h))+(1,)
mats={};emit={}
for c,h in palette.items():
 m=bpy.data.materials.new(c);m.diffuse_color=color(h);m.use_nodes=True;mats[c]=m
 n=m.node_tree.nodes.get('Principled BSDF');n.inputs['Base Color'].default_value=color(h)
 if c in ('steel','gold','bronze'):n.inputs['Metallic'].default_value=.53
 if c=='glass':
  n.inputs['Alpha'].default_value=.24;m.diffuse_color=(*color(h)[:3],.24)
 if c in ['red','white','beam0','beam1']:
  n.inputs['Base Color'].default_value=(.025,.035,.05,1);n.inputs['Emission Color'].default_value=color(h)
  emit[c]=n.inputs['Emission Strength']
data=json.load(open(p/'meshes.json'));coll={};objs={}
for k,(meta,v,f) in data.items():
 c,j,d,side,part=meta
 if j not in coll:
  col=bpy.data.collections.new('%02d  %s'%(j+1,shots[j][1]));s.collection.children.link(col);coll[j]=col
 mesh=bpy.data.meshes.new(k);mesh.from_pydata(v,[],f);mesh.update()
 obj=bpy.data.objects.new(k,mesh);coll[j].objects.link(obj);objs[k]=obj;mesh.materials.append(mats[c])
 center=sum((mu.Vector(a) for a in obj.bound_box),mu.Vector())/8
 mesh.transform(mu.Matrix.Translation(-center));obj.location=center;obj['rest']=list(center)
cam=bpy.data.objects.new('Camera',bpy.data.cameras.new('Assembly'));s.collection.objects.link(cam);s.camera=cam
cam.data.type='ORTHO';cam.data.clip_end=5000
def key(o,a,v,f):
 setattr(o,a,v);o.keyframe_insert(a,frame=f)
start=1
for noct,rows in enumerate([shots,night]):
 for i,row in enumerate(rows):
  last=start+row[0]*24-1
  s.timeline_markers.new(('СВЕТ  ' if noct else '')+row[1],frame=start)
  for fr in [start,last]:key(bg.inputs[1],'default_value',.18 if noct else 1.12,fr)
  for k,o in objs.items():
   meta=data[k][0];idx=0 if noct else i
   hide=pose(k,meta,idx,0)==None
   for tag in ['hide_viewport','hide_render']:key(o,tag,hide,start)
   if hide:continue
   moving=pose(k,meta,idx,0)!=pose(k,meta,idx,1)
   for fr in (list(range(start,last,5))+[last] if moving else [start,last]):
    d=pose(k,meta,idx,(fr-start)/(last-start));key(o,'location',mu.Vector(o['rest'])+mu.Vector(d),fr)
  for fr in list(range(start,last,6))+[last]:
   t=(fr-start)/(last-start);target,dr,h=camera(row,t,noct)
   key(cam,'location',mu.Vector(target)+600*mu.Vector(dr),fr)
   key(cam,'rotation_euler',(-mu.Vector(dr)).to_track_quat('-Z','Y').to_euler(),fr)
   key(cam.data,'ortho_scale',h*16/9,fr)
   for c,val in zip(['red','white','beam0','beam1'],power(i,t) if noct else [.8,.7,.6,.6]):
    key(emit[c],'default_value',val*3,fr)
  start=last+1
s.frame_end=start-1;s.frame_set(1)
for a in bpy.context.screen.areas:
 if a.type=='VIEW_3D':
  v=a.spaces.active;v.region_3d.view_perspective='CAMERA';v.clip_end=5000;v.overlay.show_overlays=False;v.shading.color_type='MATERIAL'
  v.region_3d.view_distance=550;v.region_3d.view_location=(0,670,0)
for marker in s.timeline_markers:
 s.frame_set(marker.frame)
 assert any(not o.hide_render for o in objs.values())
 print(marker.frame,marker.name,sum(not o.hide_render for o in objs.values()))
s.frame_set(1)
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(p/'Deck_Assembly.blend'),compress=True)
