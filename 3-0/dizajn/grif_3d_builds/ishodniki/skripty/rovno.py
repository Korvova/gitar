# Монте-Карло: как ровно светится верхнее ребро струны 2x100x10 (z 9..19)
import numpy as np, json
n=1.5; rng=np.random.default_rng(3)
lo=np.array([-1.,-50,9]);hi=np.array([1.,50,19])
def fres(c):  # отражение изнутри/снаружи при косинусе c, из n1 в n2
    def f(c,a,b):
        s2=(a/b)**2*(1-c*c); t=np.sqrt(np.clip(1-s2,0,1)); rs=((a*c-b*t)/(a*c+b*t+1e-12))**2; rp=((a*t-b*c)/(a*t+b*c+1e-12))**2
        return np.where(s2>=1,1,.5*(rs+rp)),t
    return f
F=fres(0)
def lam(N,ax,sg):
    u,v=rng.random((2,N)); r=np.sqrt(u);p=2*np.pi*v; d=np.stack([r*np.cos(p),r*np.sin(p),np.sqrt(1-u)*sg],1)
    return d if ax==2 else d[:,[0,2,1]]
def vhod(P,D):
    inv=1/np.where(abs(D)<1e-9,1e-9,D); t0=(lo-P)*inv;t1=(hi-P)*inv; a=np.minimum(t0,t1);b=np.maximum(t0,t1); tn=a.max(1);tf=b.min(1); ok=(tn<tf)&(tn>0); k=a.argmax(1); return ok,tn,k
def run(P,D,ls,la,matt_top=False,prof=lambda y:np.ones(len(y)),loss=0.,g=.0):
    ok,t,k=vhod(P,D); P=P[ok]+D[ok]*t[ok,None];D=D[ok];k=k[ok]; N0=len(ok)
    c=abs(D[np.arange(len(D)),k]); R,ct=F(c,1,n); a=rng.random(len(D))>R; P,D,k,c,ct=P[a],D[a],k[a],c[a],ct[a]
    s=np.sign(D[np.arange(len(D)),k]); D=D/n; D[np.arange(len(D)),k]=s*ct; D/=np.linalg.norm(D,axis=1)[:,None]; P=np.clip(P,lo+1e-6,hi-1e-6)
    W=np.ones(len(P)); out=[]; into=len(P)/N0
    for it in range(4000):
        if not len(P): break
        inv=1/np.where(abs(D)<1e-9,1e-9,D); tt=np.maximum((lo-P)*inv,(hi-P)*inv); kk=tt.argmin(1); tw=tt.min(1)
        sc=rng.exponential(ls,len(P)) if ls else np.full(len(P),1e9); st=np.minimum(sc,tw); P=P+D*st[:,None]; W=W*np.exp(-st/la)
        h=sc>=tw; i=np.where(~h)[0]
        if len(i): z=2*rng.random(len(i))-1;p=2*np.pi*rng.random(len(i));q=np.sqrt(1-z*z); D[i]=np.stack([q*np.cos(p),q*np.sin(p),z],1)
        j=np.where(h)[0]; kj=kk[j]; c=abs(D[j,kj]); R,_=F(c,n,1.); top=(kj==2)&(D[j,2]>0)
        if matt_top:
            mt=top&(rng.random(len(j))<prof(P[j,1])); R=np.where(mt,.5,R)
        ex=rng.random(len(j))>R; e=j[ex]; T=top[ex]; out.append(np.c_[P[e][:,1],W[e],T])
        r=j[~ex]; D[r,kk[r]]*=-1; W[r]*=1-loss
        if matt_top:
            q=j[(~ex)&mt]
            if len(q): D[q]=lam(len(q),2,-1)
        keep=np.ones(len(P),bool); keep[e]=False; keep&=W>1e-3; P,D,W=np.clip(P[keep],lo+1e-7,hi-1e-7),D[keep],W[keep]
    o=np.concatenate(out); t=o[o[:,2]>0]; hst,_=np.histogram(t[:,0],np.linspace(-47.5,47.5,20),weights=t[:,1]); return hst/N0,into
def show(n_,h,into): print('%-46s мин/макс %.2f  верх %.1f%% света  '%(n_,h.min()/h.max(),100*h.sum()),(h/h.max()).round(2).tolist())
N=250000
def strip():
    y=np.where(rng.random(N)<.5,rng.uniform(5,55,N),rng.uniform(-58.7,-8.7,N)); P=np.c_[rng.uniform(-.75,.75,N),y,np.full(N,4.5)]; return P,lam(N,2,1)
def tochka(y): return np.c_[rng.uniform(-1,1,N),y+rng.uniform(-1,1,N),np.full(N,4.5)],lam(N,2,1)
def torec(two):
    s=np.where(rng.random(N)<.5,1,-1) if two else np.ones(N); D=lam(N,1,1); D[:,1]*=-s; return np.c_[rng.uniform(-.8,.8,N),s*51.2,17+rng.uniform(-.8,.8,N)],D
R={}
gr=lambda e,p: (lambda y: e+(1-e)*(1-abs(y)/50)**p)
C=dict(la=150,matt_top=True,loss=.01)
for nm,mk,kw in(('A лента снизу, натуральный PETG, матовый верх',strip,dict(ls=15,**C)),('A лента снизу, полумолочная ls 5',strip,dict(ls=5,**C)),('A один диод снизу, натуральный',lambda:tochka(-10.),dict(ls=15,**C)),
 ('B один торец, прозрачная, ровный мат',lambda:torec(0),dict(ls=60,**C)),
 ('B один торец, прозрачная, мат растет к дальнему',lambda:torec(0),dict(ls=60,prof=lambda y:.03+.97*((50-y)/100)**1.5,**C)),
 ('B два торца, мат гуще к середине .05',lambda:torec(1),dict(ls=60,prof=gr(.05,1),**C)),('B два торца, .02 p1.5',lambda:torec(1),dict(ls=60,prof=gr(.02,1.5),**C)),('B два торца, .0 p2',lambda:torec(1),dict(ls=60,prof=gr(.0,2),**C)),
 ('B два торца, натуральный PETG .0 p2',lambda:torec(1),dict(ls=15,prof=gr(.0,2),**C))):
    hs=0
    for _ in range(4): h,i=run(*mk(),**kw); hs=hs+h/4
    show(nm,hs,i); R[nm]=(hs/hs.max()).round(3).tolist()
json.dump(R,open('rovno.json','w'),ensure_ascii=False)
