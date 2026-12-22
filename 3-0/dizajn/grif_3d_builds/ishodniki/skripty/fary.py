# 22.12: фары «Хищник» и задние красные полосы (геометрия из git optika_deki), провода к плате
import itertools,os,math,json,numpy as np,trimesh; os.chdir(os.path.dirname(os.path.abspath(__file__))+"/conv")
s_=open("../vhod.py",encoding="utf-8").read(); exec(s_[s_.index("src=open"):s_.index("PS=14.5")])
PS=14.5
def bar(p,q,d):
    v=Vector(*q)-Vector(*p); return Plane(origin=p,z_dir=v.normalized()).location*extrude(Circle(d/2),v.length)
a=2**-.5
F=Plane(origin=(75,145.85,18.8),x_dir=(a,a,0),z_dir=(.5,-.5,a))
def fl(s): return mirror(F.location*s,Plane.YZ)
def B(x0,x1,y0,y1,z0,z1): return kub(x0,x1,y0,y1,z0,z1)
ol=json.load(open("../opt/Flow/lin.json"))["outline"]
def prism(o,z0,z1):
    w=Wire(Polyline(*[(x,y) for x,y in ol],close=True).edges()); f=Face(w)
    if o: f=offset(f,o,kind=Kind.INTERSECTION).face()
    return extrude(Pos(0,0,z0)*f,z1-z0)
def solid(m):
    fs=[Face(Wire(Polyline(*[tuple(p) for p in t],close=True).edges())) for t in m.triangles]
    s=Solid(Shell(fs)); return s if s.volume>0 else Solid(s.wrapped.Reversed())
# --- перед
g=I("bok_grif")
g-=fl(prism(.12,-16.2,12)); g-=fl(B(-16.2,24.2,-6.6,9.4,-18.6,-16)); 
for x,y in((-24,4),(28,8)): g-=fl(cz(1.55,x,y,-20,-16))
vx=-54.5; CP=[(-55.5,149.5,4.6),(vx,158,8.8),(vx,236.5,8.8),(-27,236.5,9.8),(-27,243.1,9.8)]
g-=fl(cz(1.7,-11.2,1.53,-22.5,-16)); wf=trub(CP,2,4); g-=trub(CP[:3]+[(-38,236.5,9.42)],3.4,4)
out("bok_grif_f",g)
# чашки смотрят вдоль грифа: ближний свет в бок у деки, дальний у порожка (замысел git Hunter/Orbit)
AX=np.array([[-a,a,0],[.5,.5,a],[-.5,-.5,a]]); OL=np.array([-75,145.85,18.8]); gl=lambda p: OL+np.array(p)@AX
SV={"b":((0,1,-7),(-26,18,-4)),"d":((18,0,-8),(-26,-150,0))}
def osj(k):
    c,t=SV[k]; d=AX@(np.array(t)-gl(c)); return np.array(c,float),d/np.linalg.norm(d)
def cy(c,d,r,z0,z1): return Plane(origin=tuple(c+d*z0),z_dir=tuple(d)).location*extrude(Circle(r),z1-z0)
der=B(-15.7,23.7,-6.1,9,-18.25,-17); luch={}
for k in "bd":
    c,d=osj(k); luch[k]=(gl(c).tolist(),(d@AX).tolist()); h=np.array([d[0],d[1],0]); h/=np.linalg.norm(h)
    m=c-d*4.2; zt=m[2]; pl=Plane(origin=(m[0],m[1],-17.5),x_dir=tuple(h),z_dir=(0,0,1))
    der+=pl.location*(Pos(0,0,(zt+17.5)/2-.8)*Box(5.5,4,zt+17.5-1.6)); der+=cy(c,d,4.8,-8,0)
for k in "bd":
    c,d=osj(k); der-=cy(c,d,4.1,-5,.5); der-=cy(c,d,3.1,-7,-4); der-=cy(c,d,4.1,-9.5,-6.4)
der-=cz(2.3,-11.2,1.53,-20,-15); der-=B(23.9,30,-10,12,-19,-15.9); print("держатель",len(der.solids()),der.is_valid); out("fara_chashki",Compound(fl(der).solids()))
P_=[];Lq=[]
for k in "bd":
    c,d=osj(k); pq=Plane(origin=tuple(c-d*7.4),z_dir=tuple(d)).location*(Pos(0,0,-.4)*Box(1.6,.8,.8)); P_+=fl(cy(c,d,4,-7.4,-6.4)).solids()+fl(pq).solids(); q=Plane(origin=tuple(c-d*6.4),z_dir=tuple(d)).location*extrude(Rectangle(3.5,3.5),1.1); Lq+=fl(q).solids()
    out("fara_linza_"+k,fl(cy(c,d,4,-4.9,0)))
out("fara_plata",Compound(P_)); out("fara_led",Compound(Lq))
KOB=[B(-14.5,23,6,8.7,-17,-15.5),B(-9,28.5,-7.8,-5.1,-16.15,-14.65)]
out("fara_kob",Compound([q for b in KOB for q in fl(b).solids()]))
g3=lambda p: tuple(float(v) for v in gl(p))
WV=[[(-11.2,1.53,-21.4),(-11.2,1.53,-15.9),(-11.2,-4.6,-15.9),(10.6,-4.6,-15.9),(11.4,2.5,-13),(9.2,4.4,-9.6)],
[(10.6,-4.75,-14.8),(27.6,-3.6,-14.2),(28.6,2.2,-11.6),(26.6,3.5,-10.6)],
[(-11.2,1.53,-15.7),(-15.6,3.2,-15.9),(-15.6,7.3,-16.2)],[(-11.2,-4.4,-15.6),(-10.1,-6.4,-15.4)]]
def lom(P,d):
    r=None
    for p,q in zip(P,P[1:]): b=bar(p,q,d)+Pos(*q)*Sphere(d/2); r=b if r is None else r+b
    return r
out("w_fara_v",Compound([q for w in WV for q in lom([g3(p) for p in w],1.0).solids()]))
json.dump(luch,open("../luch.json","w"))
out("fara_shtifty",Compound([q for x,y in((-24,4),(28,8)) for q in fl(cz(1.5,x,y,-19.8,-13)).solids()]))
# --- зад
def dil(m,r): return trimesh.convex.convex_hull(np.vstack([m.convex_hull.vertices+np.array(d)*r for d in itertools.product((-1,1),repeat=3)]))
E=trimesh.load("../fary_m/Edge.stl"); PC=trimesh.load("../fary_m/PCB.stl")
P=np.vstack([E.convex_hull.vertices,PC.vertices]); hull=trimesh.convex.convex_hull(np.vstack([P*1.0,E.convex_hull.vertices+np.array([-.45,1.5,1.2])]))
hull=dil(hull,.12)
H=solid(hull); print("H",len(hull.faces),H.volume,H.is_valid)
L=Plane(origin=O,x_dir=(-math.cos(math.radians(A)),math.sin(math.radians(A)),0),z_dir=(0,0,1)); loc=lambda s:L.location*s
def PP(d,dz): q=loc(Pos(-d,0,dz)*Box(.1,.1,.1)).center(); return (q.X,q.Y,q.Z)
dk=lambda x:(136.85+x)/math.cos(math.radians(A))
zad=[(-67.5,494.6,14.8),(-66,480,8),PP(dk(-61),2.9),PP(dk(-32),2.9),(-32,402,12.2),(-32,379,12.2)]
wl=wr0=trub(zad+[(-27,371.5,12),(-27,363.8,12)],2,4)
T_,ex=trimesh.bounds.oriented_bounds(PC); T_=np.linalg.inv(T_); o=np.argsort(ex); ez=T_[:3,o[0]]; exx=T_[:3,o[2]]
RG=trimesh.load("../fary_m/RGB.stl"); cp=PC.bounds.mean(0); ez=ez*np.sign((RG.bounds.mean(0)-cp)@ez)
zk=Plane(origin=tuple(cp-ez*ex[o[0]]/2),x_dir=tuple(exx),z_dir=tuple(ez)).location*extrude(Rectangle(37.5,2.7),1.5)
c2=dil(PC,.12); HP=solid(c2)
ch=trub(zad[:4],3.4,4)
for n in("bok_hvost","bok_hvost_vh"):
    b=I(n); b-=H; b-=HP; b-=ch; print(n,b.volume/1000); out(n+"_f",b)
out("w_fara",wf); out("w_zad_l",wl); out("w_zad_p",mirror(wr0,Plane.YZ))
out("zad_led",zk)
# --- короб, лоток, плата
def hooks(k,s):
    for y in(383,394):
        h=prizma_xz([(-33.4,2.8),(-25,11.2),(-25,15.8),(-26.8,15.8),(-26.8,13.2),(-28.7,11),(-33.4,11)],y,y+3); k+=h if s<0 else mirror(h,Plane.YZ)
    return k
k=I("deka10n"); k-=loc(cx(4.5,0,0,-125,-95)); hb=bar(PP(dk(-61),2.9),PP(dk(-30),2.9),5.6); k-=hb; k-=mirror(hb,Plane.YZ)
k=hooks(hooks(k,-1),1); out("deka10v",k.clean())
q=bar((-45,236.5,9.15),(-27,236.5,9.84),3.4); 
k=I("deka09n"); k-=q; k-=mirror(q,Plane.YZ); out("deka09f",k)
k=I("lotok"); k-=q; k-=mirror(q,Plane.YZ); out("lotok_f",k)
kol=[*I("plata_kolodki2").solids()]
for b in(kub(-28.7,-25.1,243.1,249,8.15,12.4),kub(25.1,28.7,243.1,249,8.15,12.4),kub(-29,-24.4,357,363.8,8.15,14),kub(24.4,29,357,363.8,8.15,14),kub(21.7,27.7,228.5,234.5,8.15,12.4),kub(12,18,357.5,363.5,8.15,12.4)): kol.append(b.solids()[0])
out("plata_kolodki3",Compound(kol))
w=trub([P for P in [PP(26.8,2),PP(46,0),PP(dk(-29.1),0),(-29.1,402,13.4),(-29.1,379,13.4),(-17.5,370.5,12),(-17.5,363.8,12)]],3.6,3.5); out("w_pitanie",w)
