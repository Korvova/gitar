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
def run(P,D,ls,la,matt_top=False,bot=None,prof=lambda y:np.ones(len(y)),loss=0.,g=.0):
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
            mt=top&(rng.random(len(j))<prof(P[j,1])); R=np.where(mt,.5,R); mb=((kj==2)&(D[j,2]<0)&(rng.random(len(j))<(bot(P[j,1]) if bot else 0)))
        ex=rng.random(len(j))>R; e=j[ex]; T=top[ex]; out.append(np.c_[P[e][:,1],W[e],T])
        r=j[~ex]; D[r,kk[r]]*=-1; W[r]*=1-loss
        if matt_top:
            q=j[(~ex)&mt]
            if len(q): D[q]=lam(len(q),2,-1)
            q=j[(~ex)&mb]
            if len(q): D[q]=lam(len(q),2,1)
        keep=np.ones(len(P),bool); keep[e]=False; keep&=W>1e-3; P,D,W=np.clip(P[keep],lo+1e-7,hi-1e-7),D[keep],W[keep]
    o=np.concatenate(out); t=o[o[:,2]>0]; hst,_=np.histogram(t[:,0],np.linspace(-47.5,47.5,20),weights=t[:,1]); return hst/N0,into
def show(n_,h,into): print('%-46s мин/макс %.2f  верх %.1f%% света  '%(n_,h.min()/h.max(),100*h.sum()),(h/h.max()).round(2).tolist())

N=150000
def strip():
    y=np.where(rng.random(N)<.5,rng.uniform(5.2,55.2,N),rng.uniform(-58.8,-8.8,N)); return np.c_[rng.uniform(-1,1,N),y,np.full(N,5.15)],lam(N,2,1)
def torec():
    s=np.where(rng.random(N)<.5,1,-1); D=lam(N,1,1); D[:,1]*=-s; return np.c_[rng.uniform(-1.5,1.5,N),s*51.4,rng.uniform(15.55,18.55,N)],D
gr=lambda e,p,m=1:(lambda y:m*(e+(1-e)*(1-np.minimum(abs(y)/50,1))**p))
z=lambda y:0*y
C=dict(la=150,matt_top=True,loss=.01); W0=None
# мощность: А 100 мм ленты, Б 2x3 мм окна из 12,5 мм
for ls in(15,40):
  one=lambda y:1+0*y
  for nm,mk,kw,w in(("A гладкий низ",strip,dict(prof=z),100),("A низ матовый",strip,dict(prof=z,bot=one),100),("A низ мат,верх нас",strip,dict(prof=gr(.02,1.5),bot=one),100),("Б всё гладкое",torec,dict(prof=z),30),("Б низ матовый",torec,dict(prof=z,bot=one),30),("Б низ мат,верх нас",torec,dict(prof=gr(.02,1.5),bot=one),30),("Б низ полумат .3",torec,dict(prof=z,bot=lambda y:.3+0*y),30),("Б верх насечка",torec,dict(prof=gr(.02,1.5)),30),("Б низ насечка",torec,dict(prof=z,bot=gr(.02,1.5)),30)):
    hs=0
    for _ in range(2): h,i=run(*mk(),ls=ls,**kw,**C); hs=hs+h/2
    if W0 is None: W0=(hs*w).mean()
    print("ls",ls,nm.ljust(16),"мин/макс %.2f"%(hs.min()/hs.max()),"яркость отн. %.2f, середина %.2f"%((hs*w).mean()/W0,(hs*w)[8:11].mean()/W0),(hs/hs.max()).round(2).tolist())
