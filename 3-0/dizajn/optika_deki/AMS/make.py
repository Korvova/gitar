"""Generate a keyed two-material front lens from the approved Flow geometry."""
import os, shutil, tempfile, json, numpy as np, trimesh, manifold3d as md
from pathlib import Path
here=Path(__file__).resolve().parent
os.chdir(here.parent)
with tempfile.TemporaryDirectory() as temp:
 for f in ['flow.py','look.py','thin.py','deck.json','facet.py']:shutil.copy(f,temp)
 os.chdir(temp);os.mkdir('Flow')
 env={}
 try:exec(open('flow.py',encoding='utf-8-sig').read(),env)
 finally:os.chdir(here.parent)
M=md.Manifold;CS=md.CrossSection
g=env['thin'];wall=env['shell'];curve=env['curve'];strip=env['strip']
outline=CS([np.array(env['outline'])])
if outline.is_empty():outline=CS([np.array(env['outline'])[::-1]])
def poly(a):
 a=np.asarray(a)
 return CS([a],md.FillRule.EvenOdd)
def extr(a):return a.extrude(45).translate([0,0,-30])
def smooth(a,r):return a.offset(-r).offset(r,circular_segments=32).simplify(.015)
# White inserts follow the outer surface with a shoulder inside the glass.
top=poly(curve([-34,6.5],[-8,7.5],[14,9.7],[40.4,15])+[[34,3.2],[32,1.2],[28,1.0],[32.1,9.35]]+curve([32,9.35],[10,6.3],[-7,4.55],[-34,6.5])[1:-1])
bot=poly(strip(curve([-15.7,-5.35],[-6,-8.2],[11,-8.7],[28.6,-7.6]),1.04,1.45))
limit=outline.offset(-1.18)
for x,y in [(-24,4),(28,8)]:limit-=CS.circle(2.55,44).translate((x,y))
for x in [-4,12]:limit-=CS.circle(5.25,48).translate((x,-.35))
top=smooth((top.offset(.27)^outline.offset(-.94)),.51)
bot=smooth(bot^limit,.49)
def plug(a):
 outer=extr(a)
 lip=extr(a.offset(.32,circular_segments=24).simplify(.012))^wall.translate([0,0,-.88])
 return (outer+lip)-wall.translate([0,0,-1.32])
hicut,locut=map(plug,[top,bot])
hi,rest=g.split(hicut);lo,body=rest.split(locut)
body=body.simplify(.0001)
for name,a in zip(['source','smoke','high','low'],[g,body,hi,lo]):
 print(name,a.status(),a.volume(),a.bounding_box(),[round(q.volume(),4) for q in a.decompose()][:8])
print('area',top.area(),bot.area(),outline.area())

# Recesses behind the milk insert for a separate flex with three RGB emitters.
box=env['box'];loc=env['loc']
flex=box(34.6,2.4,.22,5.25,-7.30,-16.01)
emit=M();pocket=box(35,2.8,.58,5.25,-7.30,-16.01)
for x,y in [(-10,-7.12),(4,-7.43),(21,-7.43)]:
 emit+=box(2,2,.84,x,y,-15.48)
 pocket+=box(2.52,2.52,1.45,x,y,-15.35)
adh=box(34.6,2.4,.10,5.25,-7.30,-16.17)
# Passage for a flexible tail towards the main PCB between the cups
tail=box(3.6,3.7,1.8,4,-4.75,-16.1)
body=(body-pocket-tail).simplify(.0001)
print('clearance',[(a^(emit+flex+adh)).volume() for a in [body,env['cup'],env['local'](env['body']),env['board']]])
for a in [body,hi,lo]:
 b=a.to_mesh();tr=trimesh.Trimesh(b.vert_properties,b.tri_verts);print(tr.is_volume,len(a.decompose()),tr.volume)
def vf(a):
 b=a.to_mesh()
 return [b.vert_properties.tolist(),b.tri_verts.tolist()]
parts=dict(Smoke=body,Upper=hi,Lower=lo,Flex=flex,Pixel=emit,Film=adh)
# Mask is a skin on the inside of the smoked front, clear at both round optics.
voids=CS.circle(4.8,64).translate([-4,-.35])+CS.circle(4.8,64).translate([12,-.35])
masktool=(wall.translate([0,0,-.62])-wall.translate([0,0,-1.36]))^extr(outline.offset(.3)-voids)
shade,smoked=body.split(masktool)
print('mask volumes',[(k.volume(),len(k.decompose())) for k in [shade,smoked]])
parts.update(Black=shade,Outer=smoked)
world={}
for k,a in parts.items():
 world[k+'_R']=vf(loc(a));world[k+'_L']=vf(loc(a).mirror((1,0,0)))
(here/'world.json').write_text(json.dumps(world,separators=(',',':')))

for k,a in parts.items():
 b=a.to_mesh()
 tr=trimesh.Trimesh(b.vert_properties,b.tri_verts)
 print(k,tr.is_volume, np.round([j.volume() for j in a.decompose()],5)[:10])
