import json,numpy as np,manifold3d as m,struct,os
M=m.Manifold
d=json.load(open('deck.json'));out={};os.chdir('Flush')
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

def blade(gap):
 return M.hull_points([(x,y,z) for x,h in [(-33-gap,3+gap),(-31-gap,4.7+gap),(28+gap,3.35+gap),(33+gap,1.5+gap)] for y in (-h,h) for z in (-3.8,7)])
socket=M()
for x in (-29,28.7):socket+=cyl(1.45,7.2,x,0,-8.8)
cut=blade(.2)+box(52.4,5.6,10,0,0,-8)+socket
board=box(50,5,.35,0,0,-12.825)
chips=M()
for j in range(3):chips+=box(3.5,3.5,2.15,(j-1)*50/3,0,-11.575)
def local(a):return a.transform(np.column_stack((T[:,:3].T,-T[:,:3].T@pos)))
stl('TestBase',box(76,18,16,0,0,-8)-cut-cyl(2.2,6,-22,0,-17))
stl('TestLens',(blade(0)^box(80,20,10,0,0,-5))-socket)
for i in (2,3):
 front=i==2;side='Front' if front else 'Rear';orig=shape(i);seam=580 if front else 790
 if front:
  u=unit(np.array([1.,1.,-.098]));w=unit(np.array([.37,-.272,1.]));pos=np.array([76.,532.,21.75])
  rows=[(544,62,86,-9,-8),(562,51,98,-25,7),(580,51,99,-27,13),(647,51,97,-27,13),(679,51,87,-24,12),(702,57,75,-9,-8)]
  pins=[(46,-12),(104,-9)];exitY=610
 else:
  u=unit(np.array([1.,-.387,0.]));w=unit(np.array([.387,1.,0.]));pos=np.array([88.,869.62,0.])
  rows=[(706,97,109,-12,-11),(726,89,117,-26,5),(752,73,124,-27,11),(790,51,128,-27,12),(813,51,123,-26,11),(835,61,113,-9,-8)]
  pins=[(46,-12),(134,-8)];exitY=810
 T=np.array([u,np.cross(w,u),w,pos]).T
 def loc(a):return a.transform(T)
 cavity=profile(rows)

 start=T@[-23,0,-16,1];q=np.array([start[0],seam,start[2]])
 end=np.array([start[0],exitY,start[2]])
 cross=M.hull_points([(x,exitY+dy,end[2]+dz) for x in (31,end[0]+1) for dy,dz in [(0,3),(0,-3),(-3,0),(3,0)]])
 wire=loc(cyl(2.1,6,-23,0,-17))+bar(start,q,2.2)+bar(q,end,2.2)+cross
 h=orig-cavity-loc(cut)-wire
 lens=(orig^loc(blade(0)))-loc(socket)
 print('lens',local(lens).bounding_box(),len(lens.decompose()),'socket outward leak', (loc(socket)-orig).volume())
 print('interference', (lens^h).volume(), (loc(board)^h).volume(),'wire connection',(wire^loc(cut)).volume())
 for hand in [1,-1]:
  b=local(lens)
  if hand<0:b=b.mirror((0,1,0))
  stl(side+'Lens_'+('R' if hand==1 else 'L'),b)
 for x,z in pins:h-=bar([x,seam-6,z],[x,seam+6,z],1.65)
 print('volumes',orig.volume(),h.volume(),'areas',orig.surface_area(),h.surface_area(),'wire',start,end)
 for j,k in enumerate((-1,1)):
  part=h^box(400,400,300,0,seam+k*200,0)
  a=part.rotate([90*k,0,0]);b=a.to_mesh();t=b.vert_properties[b.tri_verts];n=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]);l=np.linalg.norm(n,axis=1);mask=(n[:,2]<-.708*l)&(t[:,:,2].mean(1)>a.bounding_box()[2]+.15)
  print(j,part.status(),len(part.decompose()),'overhang',l[mask].sum()/2,'largest',l[mask].max(initial=0)/2,'bed',-n[(t[:,:,2].mean(1)<a.bounding_box()[2]+.05),2].sum()/2)
  put(side+str(j),part);stl(side+str(j)+'_R',a);stl(side+str(j)+'_L',a.mirror((1,0,0)));print('pieces',len(part.decompose()))
 put(side+'Light',lens)
 put(side+'Board',loc(board))
 put(side+'LED',loc(chips))
 put(side+'Pins',loc(socket))
 core=shape(i+7)-wire-wire.mirror((1,0,0));put('Core'+str(i),core);stl('Core'+str(i)+'_assembly_only',core)
json.dump(out,open('parts.json','w'))



