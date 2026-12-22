# 22.12: дека + провода + место платы. Координаты модели (y = y_git - 373.55)
import os; os.chdir(os.path.dirname(os.path.abspath(__file__))+"/conv")
from build123d import *
def one(p): return max(import_step(p).solids(),key=lambda s:s.volume)
def kub(x0,x1,y0,y1,z0,z1): return Pos((x0+x1)/2,(y0+y1)/2,(z0+z1)/2)*Box(x1-x0,y1-y0,z1-z0)
def cz(r,x,y,z0,z1): return Pos(x,y,(z0+z1)/2)*Cylinder(r,z1-z0)
def cx(r,y,z,x0,x1): return Pos((x0+x1)/2,y,z)*Rot(0,90,0)*Cylinder(r,abs(x1-x0))
H=lambda b: b.rotate(Axis((0,21,0),(0,0,1)),180)
def out(n,b):
    b=b if isinstance(b,(Solid,Compound)) else Compound(list(b)); s=b.solids(); q=b.bounding_box()
    print(n,len(s),[round(t.volume/1000,2) for t in s][:8],all(t.is_valid for t in s),[round(v,1) for v in (q.min.X,q.max.X,q.min.Y,q.max.Y,q.min.Z,q.max.Z)],flush=True)
    export_step(b,n+".step")
def prizma_xz(pts,y0,y1):      # многоугольник в плоскости xz, вытянут по y
    f=Face(Wire.make_polygon([Vector(x,y0,z) for x,z in pts],close=True)); return Solid.extrude(f,Vector(0,y1-y0,0))
def lenta(pts,r,t,x0,x1):      # плоский шлейф: путь в плоскости yz
    with BuildSketch(Plane.YZ.offset(x0)) as s:
        with BuildLine() as l:
            FilletPolyline(*pts,radius=r)
        trace(l.line,line_width=t)
    return extrude(s.sketch,amount=x1-x0)
def trub(pts,d,r):             # круглый жгут по точкам со скруглением
    with BuildPart() as p:
        with BuildLine() as l: FilletPolyline(*pts,radius=r)
        with BuildSketch(Plane(l.line@0,z_dir=l.line%0)): Circle(d/2)
        sweep()
    return p.part.solids()[0]
XF=5.75                        # новый винт хвоста кронштейна (было 10,25)
# --- основание: приливы под сдвинутый винт, вырез под жгут, крючки проводов
o=one("osn5.step")
def half(o,f):
    for x in (30.45,-9.95):
        o-=f(kub(x-3.3,x+3.3,-50.6,-41.9,1.0,3)); o+=f(kub(x-1.2,x+1.2,-47.2,-44.7,0,1))
    for x in (20.2+XF,-20.2+XF): o+=f(kub(x-3.2,x+3.2,-50.45,-42,0.5,2.5))
    for x in (20.2+XF,-20.2+XF): o-=f(cz(.85,x,-45.95,-1,3))
    return o
o=half(o,lambda b:b); o=half(o,H)
o-=kub(-36,-28.3,84.2,91.8,-1,3)
P=[(14.4,.5),(14.4,6.7),(9.9,6.7),(9.9,6.2),(13.2,2.9),(13.2,.5)]
for y in (12.4,40.4): o+=prizma_xz(P,y,y+1.8)
o+=prizma_xz([(17.6-x,z) for x,z in P],26.4,28.2)
out("osn6",o.clean())
# --- кронштейн: хвост короче с одной стороны, винт ближе к середине
k=one("kron4b.step"); k-=kub(8.1,14,-51,-41.6,.9,5.7); k-=cz(1.1,XF,-45.95,2,6); out("kron5",k.clean())
# --- толкатель 2: паз переехал назад, старый заполнен
t=one("shema2_05.step").moved(Location((0,-373.55,0)))
f=(t&kub(-40,-23.85,75,79,-20,5)).solids(); f=max(f,key=lambda s:s.volume)
for y in (59.0,61.0): t+=(f&kub(-40,-20,75.5,78.5,-20,5)).moved(Location((0,y-75.6,0)))
t-=prizma_xz([(-33.9,1),(-33.9,-6.2),(-27.2,-12.9),(-23,-12.9),(-23,1)],84.6,91.6)
out("tol2n",t.clean())
# --- провода платформы
z=2.6
def st(p,q): return p
a1=trub([(20.2,-39.6,12.5),(20.2,-47,12.5),(3.5,-47,12.5),(3.5,-47,2.7),(3.5,-22,2.7),(11.2,-10,z),(11.2,50,z),(3.6,64,z),(3.6,80,z),(3.6,86.4,9.5)],2.8,1.9)
b1=trub([(-20.2,-39.6,12.5),(-20.2,-47,12.5),(-3.5,-47,12.5),(-3.5,-47,2.7),(-3.5,-33,2.7),(8.3,-15,z),(8.3,50,z),(0,64,z),(0,80,z),(0,86.4,9.5)],2.8,1.9)
a2=trub([(-20.2,81.4,12.5),(-20.2,88,12.5),(-20.2,88,10.5)],2.8,1.5)
b2=trub([(20.2,81.4,12.5),(20.2,88,12.5),(10,88,10),(4,88,10)],2.8,1.9)
stv=prizma_xz([(5,7.8),(5,12.2),(-31.6,12.2),(-33.2,10.6),(-33.2,-6.1),(-27,-12.3),(-9,-12.3),(-9,-9.6),(-25.6,-9.6),(-28.8,-6.4),(-28.8,7.8)],84.9,91.3)
stv+=prizma_xz([(-21.5,-12.3),(-21.5,-10.1),(-9,-10.1),(-9,-12.3)],91.2,97.5)
out("w_motory",Compound([a1,b1])); out("w_motory2",Compound([a2,b2]))
kb=trub([(5.6,-13.3,2.3),(5.6,46,2.3),(-3.4,62,2.3),(-3.4,80,2.3),(-3.4,86.4,9.5)],2.2,1.6)
for i in range(4):
    y=3.4-14+14*i
    kb+=trub([(-.7,y,11.4),(-.7,y,2.4),(5.6,y,2.4)],.8,.6); kb+=trub([(-6.3,y,11.4),(-6.3,y,1.6),(-6.3,y-(1.4 if i else 2.1),1.6),(5.6,y-(1.4 if i else 2.1),1.6)],.8,.45)
out("w_knopki",kb.clean())
stv=stv-a1-b1-a2-b2-kb; stv=max(stv.solids(),key=lambda s:s.volume); out("w_stvol",stv)
X0,X1=-23.1,2.3
out("w_perehod",kub(-23.4,2.6,93,108,-12.85,-11.85)-kub(-22,-8.5,92,97.8,-12.5,-11))
A=lenta([(99,-10.75),(396,-10.75),(412,-17.05),(440,-17.05)],6,2,X0,X1)
def dugi(c,r,zc,lo,up,t):       # петля: низ, полукруг, верх
    g=kub(X0,X1,lo,c,zc-r-t/2,zc-r+t/2)+kub(X0,X1,up,c,zc+r-t/2,zc+r+t/2)
    return g+((cx(r+t/2,c,zc,X0,X1)-cx(r-t/2,c,zc,X0-1,X1+1))&kub(X0,X1,c,c+30,-60,60))
M=dugi(452,9.325,-9.775,352,360,2)
c=219;zc=6.2;r=4.6
F=kub(X0,X1,c,362,.6,2.6)+kub(X0,X1,c,228,9.8,11.8)+((cx(r+1,c,zc,X0,X1)-cx(r-1,c,zc,X0-1,X1+1))&kub(X0,X1,c-30,c,-60,60))
out("w_shlejf",A); out("w_petlya",M.clean()); out("w_verh",F.clean())
out("w_motor_grifa",trub([(13,190.1,6),(13,204,6),(15,213,10.8),(15,228,10.8)],3.4,3))
out("w_struny",kub(-4,4,277.6,278.6,12.5,23.8))
# --- лоток платы: постоянный профиль, печать стоя
Lp=[(32.75,-20.1),(32.75,17.4),(30.95,17.4),(30.95,9.9),(29.2,9.9),(29.2,8.35),(30.5,8.35),(30.5,6.45),(28.6,6.45),(28.6,4.0)]
prof=Lp+[(-x,q) for x,q in reversed(Lp)]+[]
lot=prizma_xz([(32.75,-20.1),(32.75,17.4),(30.95,17.4),(30.95,9.9),(29.2,9.9),(29.2,8.35),(30.5,8.35),(30.5,6.45),(28.6,6.45),(28.6,4.0),(-28.6,4.0),(-28.6,6.45),(-30.5,6.45),(-30.5,8.35),(-29.2,8.35),(-29.2,9.9),(-30.95,9.9),(-30.95,17.4),(-32.75,17.4),(-32.75,-20.1),(-30.95,-20.1),(-30.95,2.65),(30.95,2.65),(30.95,-20.1)],222,366)
VY=(240,345)
for y in VY:
    for s in (1,-1): lot-=cx(1.7,y,13.6,s*30,s*34)
out("lotok",lot.clean())
pl=kub(-30.2,30.2,224,364,6.55,8.15); out("plata",pl)
Z=8.15
det=kub(-9,9,336,361.5,Z,Z+3.2)                                         # ESP32
for x in (-15,15):
    for y in (246,270):
        det+=kub(x-10,x+10,y-9,y+9,Z,Z+1.2); det+=kub(x-4,x+4,y-4,y+4,Z+1.1,Z+2.4)
        for q in (-8,8): det+=cz(2,x+q,y+5,Z+1.1,Z+5)
det+=kub(5,25.4,292,307.2,Z,Z+1.6); det+=kub(10.7,19.7,295.1,304.1,Z+1.5,Z+5.5)
det+=kub(-25,-4,292,310,Z,Z+1.4); det+=kub(-22,-12,295,305,Z+1.3,Z+5.5); det+=cz(3,-8,300,Z+1.3,Z+7)
out("plata_detali",det)
kol=kub(-25.6,4.8,228,236,Z,Z+5.6)+kub(9.8,20.2,228,235,Z,Z+5.4)+kub(-4.4,4.4,275.2,281,Z,Z+4.25)+kub(18,29,356,363.8,Z,Z+7)
kol-=kub(X0-.2,X1+.2,227,231,9.7,11.9); kol-=cx(.1,0,0,0,1) if 0 else kub(13,17,227,230,9,12.6)
kol+=kub(X0,X1,228.2,231,8.2,9.7) if 0 else kub(-20,-19,234,235,Z,Z+5)
out("plata_kolodki",kol)
v=[]
for y in VY:
    for s in (1,-1): v.append((cx(1.5,y,13.6,s*30.9,s*38.4)+cx(2.75,y,13.6,s*29.3,s*30.94)).solids()[0])
out("vinty_lotka",Compound(v))
# --- короб и крышка
for n in ("deka09","deka10"):
    b=one(n+".step")
    for s in (1,-1): b-=cx(1.5,VY[n=="deka10"],13.6,s*32,s*38.9)
    out(n+"n",b)
YS=285; XS=[-30,-18,-6,6,18,30]
for n,y in (("deka04",YS-82),("deka05",YS+82)):
    b=one(n+".step")
    for x in XS: b-=cz(1.25,x,y,17,25)
    if n=="deka05": b-=kub(-34,34,274.6,281.6,10,30)
    out(n+"n",b)
for n in ("Sh06","Sh07"): 
    if os.path.exists(n+".step"): out("kr"+n,import_step(n+".step"))
kr=[kub(-24.9,4.1,120.2,389.95,-3.5,-2.4),kub(-24.9,4.1,50.6,120.0,-3.5,-2.4)]; out("kr_kan1",kr[0]); out("kr_kan2",kr[1])
# --- струнные модули
src=open("../dk/gitara_struny.py",encoding="utf-8").read(); src=src[:src.index("# ====== ОСНОВАНИЕ под 6")]
g={}; exec(src,g)
out("str_modul",g["mod"].solids()[0]); out("str_palka",(Pos(0,-50,9)*g["palka07"]).solids()[0]); out("str_skoba",(Pos(0,0,9)*g["skoba"]).solids()[0])
