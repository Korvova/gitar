import trimesh,numpy as np
from boka2 import NEED,r
from scipy.spatial import cKDTree
for i in range(2):
    raw=trimesh.load("gitar_ro/3-0/dizajn/nakladki/stl_nakladki/detal_0%d.stl"%i); raw.apply_translation([0,-373.55,0])
    o=trimesh.load("boka/detal_0%d_provoda.stl"%i)
    for n in NEED[i]:
        c=r[n]; p,fi=trimesh.sample.sample_surface(c,9000,seed=1); nr=c.face_normals[fi]; ins=raw.contains(p+nr*.05); p,nr=p[ins],nr[ins]
        loc,ri,_=o.ray.intersects_location(p+nr*.02,nr,multiple_hits=False); d=np.full(len(p),99.); d[ri]=np.linalg.norm(loc-p[ri],axis=1)
        for lim in(.4,.8,1.2):
            q=p[d<lim]; 
            if len(q):
                t=cKDTree(q); used=np.zeros(len(q),bool); cl=[]
                for k in range(len(q)):
                    if not used[k]:
                        j=t.query_ball_point(q[k],6); used[j]=True; cl.append((len(j),q[k].round(0).tolist()))
                print(i,n,"стенка <",lim,"доля %.1f%%"%(100*len(q)/len(p)),sorted(cl,reverse=True)[:6])
    # насколько настоящая поверхность выше/ниже накладки
    if i==0: parts=["fara_steklo"]; import glob
from build123d import import_step
import math
A=math.degrees(math.atan2(-133.9+139.7,20)); O=np.array((-136.85,450,-4)); ca,sa=math.cos(math.radians(A)),math.sin(math.radians(A)); nx=np.array((-ca,sa,0)); ny=np.cross((0,0,1),nx)
raw=trimesh.load("gitar_ro/3-0/dizajn/nakladki/stl_nakladki/detal_01.stl"); raw.apply_translation([0,-373.55,0])
print("поверхность бока у планки входа, + выше лица планки:")
for z in(-10,-5,0,5,10):
    row=[]
    for y in(-20,-10,0,10,20):
        l,_,_=raw.ray.intersects_location([O+ny*y+np.array((0,0,z))+nx*30],[-nx],multiple_hits=False); row.append(round(float((l[0]-O)@nx),2) if len(l) else None)
    print(z,row)
