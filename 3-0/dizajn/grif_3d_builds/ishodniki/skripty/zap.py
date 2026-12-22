# занятое место на платформе: неподвижное S, подвижное D (все положения), для накладок
import numpy as np,trimesh,math,pickle,os
import manifold3d as M
from clash3 import st,T,H
R180=lambda a: a.translate((0,-21,0)).rotate((0,0,180)).translate((0,21,0))
def half(i,a): return a.translate((0,14*i,0)) if i in(0,2) else a.rotate((0,0,180)).translate((0,14*i,0))
def bx(x0,x1,y0,y1,z0,z1): return M.Manifold.cube((x1-x0,y1-y0,z1-z0)).translate((x0,y0,z0))
def poly(pts,z0,h):
    p=np.array(pts,float); a=np.sum(p[:,0]*np.roll(p[:,1],-1)-p[:,1]*np.roll(p[:,0],-1)); p=p if a>0 else p[::-1]
    return M.Manifold.extrude(M.CrossSection([p.tolist()],M.FillRule.Positive),h).translate((0,0,z0))
def pxz(pts,y0,y1):  # многоугольник xz
    return poly([(x,-z) for x,z in pts],0,y1-y0).rotate((-90,0,0)).translate((0,y0,0))
S={"osn":st("osn7"),"bokl":st("bok5l"),"bokp":st("bok5p"),"kozhp":st("kozh09d"),"kozhd":st("kozh10d"),"provoda":st("w_motory")+st("w_motory2")+st("w_knopki")+st("w_stvol2")}
k=st("kron5"); S["kron"]=k.translate((20.2,0,0))+k.translate((-20.2,0,0)); S["kron"]+=R180(S["kron"])
m=st("pokupnoe_motor_A")+st("perehodnik_A"); m=m+m.translate((-40.4,0,0)); S["mot"]=m+R180(m)
a=st("disk_a4")+st("platforma_B")+st("val_B")+st("vtulka_B"); v=st("zvezdochka1")+st("pokupnoe_vint_zvezdochki1"); 
a=a+v+v.rotate((0,0,0)).translate((-40.4,14,0)); S["priv"]=a+R180(a)
b=st("pokupnoe_vinty_bok_L")+st("pokupnoe_vinty_bok_P"); S["vbok"]=b+R180(b)
c=st("stolbik_zad1")+st("rolik1"); kn=st("pokupnoe_knopka1")+st("pokupnoe_shtok1"); S["stolb"]=M.Manifold();S["knop"]=M.Manifold();S["lenta"]=M.Manifold()
le=st("lenta_kolco")
for i in range(4): S["stolb"]+=half(i,c); S["knop"]+=kn.translate((0,14*i,0)); S["lenta"]+=half(i,le)
lock=pxz([(-2.58,17.85),(2.58,17.85),(2.58,18.24),(-2.58,18.24)],-2.5,2.5)+bx(-2.58,2.58,2.4,5.5,17.44,18.44)+bx(-1.5,1.5,3.1,4.5,17.5,22)
ch=bx(-2.8,2.8,2.4,6.4,20.24,21.04)
tel=st("telezhka") if os.path.exists("conv/telezhka.step") else None
tel=st("telezhka_old_l"); dos=st("doska_old_l")
def tilt(a,g): return a.translate((0,4.6,-17.75)).rotate((g,0,0)).translate((0,-4.6,17.75))
def union(L): return M.Manifold.batch_boolean(L,M.OpType.Add)
def mov(sgn=-1):
    xs=np.arange(-21.1,21.2,2.11); L=[]; tc=tel
    for g in(0,1.75,3.49): L.append(tilt(dos,sgn*g)); L+= [tilt(tc.translate((x,0,0)),sgn*g) for x in xs]
    L+=[(lock+ch).translate((x,0,0)) for x in xs]; return union(L)
