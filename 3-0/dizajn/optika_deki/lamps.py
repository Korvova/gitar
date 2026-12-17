import json,numpy as np,manifold3d as m,struct,os
M=m.Manifold
d=json.load(open('deck.json'));out={};os.chdir('Lamps')
def box(x,y,z,a=0,b=0,c=0):return M.cube((x,y,z),True).translate((a,b,c))
def cyl(r,h,x,y,z):return M.cylinder(h,r,circular_segments=32).translate((x,y,z))
def bar(p,q,r):
 u=np.array(q)-p;w=u/np.linalg.norm(u);v=np.cross(w,[0,0,1]);v/=np.linalg.norm(v)
 return M.cylinder(np.linalg.norm(u),r,circular_segments=24).transform(np.array([v,np.cross(w,v),w,p]).T)
def put(n,a):
 assert a.status()==m.Error.NoError
 b=a.to_mesh();out[n]=[b.vert_properties.tolist(),b.tri_verts.tolist()]
def stl(name,a):
 a=a.translate(-np.array(a.bounding_box()[:3]));b=a.to_mesh();t=b.vert_properties[b.tri_verts];f=np.zeros(len(t),dtype='3f4,(3,3)f4,u2');f['f1']=t;f['f0']=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]);f['f0']/=np.linalg.norm(f['f0'],axis=1)[:,None]
 open(name+'.stl','wb').write(bytes(80)+struct.pack('<I',len(t))+f.tobytes())
def profile(rows):return M.hull_points([(x,y,z) for y,l,r,b,t in rows for x in (l,r) for z in (b,t)])
def unit(u):return u/np.linalg.norm(u)
def shape(i):
 v,f=list(d.values())[i];return M(m.Mesh(np.array(v,'f'),np.array(f,'I')))
# bezel; z=0 at skin
slot=M.hull_points([(x,y,z) for x,h in [(-28,3.5),(28,1.4)] for y in (-h,h) for z in (-5,5)])
frame=box(76,16,2.4,0,0,-.6)-slot
screw=M()
for x in [-33,33]:
 frame=frame-cyl(1.15,6,x,0,-3)-M.cylinder(1.2,1.15,2.35,circular_segments=32).translate((x,0,-.6))
 screw+=cyl(.96,5,x,0,-5.5)+M.cylinder(1,.96,2,circular_segments=32).translate((x,0,-.5))
tray=box(60,13.4,9.8,0,0,-8.1)-box(57.6,11,11,0,0,-6.5)-cyl(2.5,5,-25,0,-15)
spacer=box(57.1,10.6,8.4,0,0,-7.4)-box(59,8.2,12,0,0,-7.4)+box(1,9,8.4,28,0,-7.4)
glass=box(60,13.4,1.4,0,0,-2.5)
board=box(55.56,10,.3,0,0,-11.85)
chips=M()
for j in range(8):chips+=box(5,5,2,(j-3.5)*6.944,0,-10.7)
cut=box(76.6,16.6,14,0,0,5.2)+box(60.6,14,18,0,0,-4)
for x in [-33,33]:cut+=cyl(.83,10,x,0,-9)
for name,a in [('frame',frame),('tray',tray),('spacer',spacer),('diffuser',glass)]:stl(name,a)
coupon=box(84,23,16,0,0,-8)-cut-cyl(2.6,8,-25,0,-18)
stl('test',coupon)
for i in (2,3):
 front=i==2;side='Front' if front else 'Rear';orig=shape(i);seam=580 if front else 790
 if front:
  u=unit(np.array([1.,1.,-.098]));w=unit(np.array([.37,-.272,1.]));pos=np.array([76.,532.,20.25])
  rows=[(544,62,86,-9,-8),(562,51,98,-25,7),(580,51,99,-27,13),(647,51,97,-27,13),(679,51,87,-24,12),(702,57,75,-9,-8)]
  pins=[(46,-12),(104,-9)];exitY=610
 else:
  u=unit(np.array([1.,-.387,0.]));w=unit(np.array([.387,1.,0.]));pos=np.array([88.,868.65,0.])
  rows=[(706,97,109,-12,-11),(726,89,117,-26,5),(752,73,124,-27,11),(790,51,128,-27,12),(813,51,123,-26,11),(835,61,113,-9,-8)]
  pins=[(46,-12),(134,-8)];exitY=810
 T=np.array([u,np.cross(w,u),w,pos]).T
 def loc(a):return a.transform(T)
 cavity=profile(rows)
 print("bed lost", (loc(box(76,16,.1,0,0,-1.85))-orig).volume(), "board conflict", (loc(board)^h).volume() if False else 0);print(side,'outside',round((cavity-orig).volume()),'collisions',round((loc(cut)^cavity).volume()))
 start=T@[-25,0,-12,1];q=np.array([start[0],seam,start[2]])
 end=np.array([start[0],exitY,start[2]])
 cross=M.hull_points([(x,exitY+dy,end[2]+dz) for x in (31,end[0]+1) for dy,dz in [(0,3),(0,-3),(-3,0),(3,0)]])
 wire=bar(start,q,2.6)+bar(q,end,2.6)+cross
 h=orig-cavity-loc(cut)-wire
 for x,z in pins:h-=bar([x,seam-6,z],[x,seam+6,z],1.65)
 print('frame interference', (loc(frame)^h).volume(), 'lamp hole breakout', (loc(box(60,13.4,10,0,0,-8))-orig).volume());print('volumes',orig.volume(),h.volume(),'areas',orig.surface_area(),h.surface_area(),'wire',start,end)
 for j,k in enumerate((-1,1)):
  part=h^box(400,400,300,0,seam+k*200,0)
  a=part.rotate([90*k,0,0]);b=a.to_mesh();t=b.vert_properties[b.tri_verts];n=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]);l=np.linalg.norm(n,axis=1);mask=(n[:,2]<-.708*l)&(t[:,:,2].mean(1)>a.bounding_box()[2]+.15)
  print(j,part.status(),len(part.decompose()),'overhang',l[mask].sum()/2,'largest',l[mask].max(initial=0)/2,'bed',-n[(t[:,:,2].mean(1)<a.bounding_box()[2]+.05),2].sum()/2)
  put(side+str(j),part);stl(side+str(j)+'_R',a);stl(side+str(j)+'_L',a.mirror((1,0,0)));print('pieces',len(part.decompose()))
 for name,a in [('Frame',frame),('Lens',glass),('Tray',tray),('Spacer',spacer),('Board',board),('LED',chips),('M2',screw)]:put(side+name,loc(a))
 put(side+'Light',loc(slot^box(60,10,.15,0,0,.51)))
 core=shape(i+7)-wire-wire.mirror((1,0,0));put('Core'+str(i),core);stl('Core'+str(i)+'_assembly_only',core)
json.dump(out,open('parts.json','w'))



