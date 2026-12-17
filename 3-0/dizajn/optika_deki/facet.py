import json,numpy as np,manifold3d as m,struct,os
M=m.Manifold
d=json.load(open('deck.json'));out={};os.chdir('Facet')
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
for i in (3,2):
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
 if front:
  u=unit(np.array([1.,1.,0.]));w=np.array([.5,-.5,2**-.5]);pos=np.array([75.,519.4,18.8])
  T=np.array([u,np.cross(w,u),w,pos]).T
  def face(points,g=0):
   return m.CrossSection([np.array(points,dtype=float)]).offset(g).extrude(42).translate((0,0,-34))
  pts=np.array(list(d.values())[2][0]);uv=(pts-pos)@T[:,:3]
  ridge=sorted((x,t-.015) for x,t,z in uv if -36.7<x<44.5 and t<17 and t>5 and z+t>7.13)
  print(len(ridge))
  # Trace the sketched silhouette in the reference camera and project onto the actual shell.
  D=unit(np.array([-.27,-1.,1.08]));X=unit(np.cross([0,0,1],D));Y=np.cross(D,X)
  P=np.array([X,-Y])*1050/284@np.diag([-1.,1.,1.])
  A=P@T[:,:3];b=[525,320]+P@(pos-[0,533,0])
  tri=uv[np.array(list(d.values())[2][1])]
  xy=tri@A.T+b
  M2=(xy[:,1:]-xy[:,:1]).transpose(0,2,1)
  good=(abs(np.linalg.det(M2))>1e-8)&(xy[:,:,0].min(1)<404)&(xy[:,:,1].min(1)<420)&(xy[:,:,1].max(1)>235)
  inv=np.linalg.inv(M2[good]);origins=xy[good,0];tri=tri[good]
  def map2(path):
   ret=[]
   for p in path:
    c=np.einsum('ijk,ik->ij',inv,p-origins)
    j=np.where((c.min(1)>-1e-6)&(c.sum(1)<1.000001))[0]
    r=tri[j,0]+np.einsum('ij,ijk->ik',c[j],tri[j,1:]-tri[j,:1])
    ret.append(r[r[:,2].argmax(),:2])
   return np.array(ret)
  def bez(a,b,c,d,n):
   t=np.linspace(0,1,n)[:,None]
   return (1-t)**3*np.array(a)+3*(1-t)**2*t*b+3*(1-t)*t**2*c+t**3*d
  lower=np.vstack((bez([399,380.65],[327,420],[192,395],[178,330],121)[:-1],bez([178,330],[173,306.786],[166,267],[161.3,243.9],65)))
  outline=map2([[378,405],[180,412],[153,319]]).tolist()+list(reversed(ridge))
  tang=np.gradient(lower,axis=0);normal=np.c_[-tang[:,1],tang[:,0]]/np.linalg.norm(tang,axis=1)[:,None]
  s=np.cumsum(np.linalg.norm(tang,axis=1));s/=s[-1]
  width=3+10*(1-np.exp(-s*7))+3*np.exp(-((s-.82)/.17)**2)
  def offset(k):return lower+normal*k[:,None]
  outer=offset(np.full(len(s),4.0))
  inner=offset(width+4)
  band=map2(np.vstack([outer[5:-10],inner[-15:10:-1]])).tolist()
  upper=map2(np.vstack([bez([352,363],[318,366],[243,332],[206,285],65),bez([206,285],[249,323],[310,356],[352,363],65)[1:-1]])).tolist()
  def wedge(g):
   base=M.hull_points([(x,y,z) for x,h in [(-41,-2),(-23,-16),(46,-16)] for y in [-29,20] for z in [h-g,6]])
   toe=M.hull_points([(x,y,z) for x in (-15,45) for y in (-28,-10) for z in (y-4.2-g,5)])
   return face(outline,g)^(base+toe)
  shell=local(orig)
  glass=shell^wedge(0)
  pin=M();socket=M()
  for x,y in [(-24,4),(28,8)]:
   socket+=cyl(1.45,7.2,x,y,-20.0)
   pin+=cyl(1.50,6.8,x,y,-19.8)
  # 2 main chambers and a common upper mixing chamber
  well=box(40,14,2.3,4,2.3,-17.1)
  board=box(39.4,13.4,1,4,2.3,-17.75)
  chips=M();cup=M();optic=M()
  for x in (-4,12):
   y=-.35
   chips+=box(3.5,3.5,1.9,x,y,-16.3)
   well+=cyl(5.85,6.6,x,y,-17)
   cup+=cyl(5.55,5.6,x,y,-16)-M.cylinder(5.8,2.85,4.8,circular_segments=32).translate((x,y,-16.1))
   optic+=cyl(4.5,.3,x,y,-10.75)
  for x in (-12,0,12,20):chips+=box(3.5,3.5,1.9,x,7.2,-16.3)
  well+=box(37,4.1,8,4,7.22,-17)
  ribbon=glass^(face(band))^ (shell.translate((0,0,-.32))-shell.translate((0,0,-1.3)))
  lens=loc(glass-socket-well)
  start=np.array([54.39559918,519.73037173,8.7998615])
  link=T@[-13,2,-20,1]
  wire=bar(start,link,1.85)+loc(cyl(1.8,5,-13,2,-21))+bar(start,q,2.2)+bar(q,end,2.2)+cross
  cut=wedge(.22)+socket+well
  h=orig-cavity-loc(cut)-wire
  print('board clearance', (board-shell).volume(),'hole', (socket-shell).volume(), 'cup', (cup^local(lens)).volume(), 'tape',(ribbon-local(lens)).volume(),'chip',(chips^cup).volume(), 'front pieces',len(glass.decompose()))
  put('Blade',loc(glass^face(upper)^(shell.translate((0,0,-.38))-shell.translate((0,0,-1.15)))));put('Signature',loc(ribbon));put('Silver',loc(cup));put('Projector',loc(optic))
  stl('Cup', (cup^box(12,12,8,-4,-.35,-13)))
  socket=pin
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





