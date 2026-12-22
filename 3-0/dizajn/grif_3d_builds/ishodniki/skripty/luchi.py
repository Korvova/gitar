# лучи фар: что встречает луч от линзы до грифа. Левая фара (x<0)
import os,sys,pickle,numpy as np,trimesh
H=os.path.dirname(os.path.abspath(__file__)); C=H+'/conv/'
SH=-373.55
def stp(n,dy=0,q=.15):
    from build123d import import_step
    b=import_step(C+n+'.step'); v,f=b.tessellate(q,.3); return trimesh.Trimesh([[p.X,p.Y+dy,p.Z] for p in v],f,process=False)
def stl(n): return trimesh.load(H+'/fary_m/%s.stl'%n)
a=2**-.5
O=np.array([-75,145.85,18.8]);X=np.array([-a,a,0]);Z=np.array([-.5,-.5,a]);Y=np.array([.5,.5,a])
def g(p): p=np.asarray(p,float); return O+p[...,:1]*X+p[...,1:2]*Y+p[...,2:3]*Z
def l(p): d=np.asarray(p,float)-O; return np.stack([d@X,d@Y,d@Z],-1)
def world():
    f=H+'/mir.pkl'
    if os.path.exists(f): return pickle.load(open(f,'rb'))
    W={n:stp(n) for n in('bok_grif_f','deka09f','deka08','deka07','fara_plata','fara_led','tol2n','kozh09b','kozh10c','osn6','bok5l','bok5p')}
    for n in('shema2_00','shema2_04','shema2_11'): W[n]=stp(n,SH)
    for n in('Upper','Lower','Outer','Black'): W[n]=stl(n)
    pickle.dump(W,open(f,'wb')); return W
