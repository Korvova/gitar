# 22.12: доделки сборки: стопоры платы, преобразователь и предохранитель, сбор датчиков струн, переходник шлейфа, винты модулей
import os,math; os.chdir(os.path.dirname(os.path.abspath(__file__))+"/conv")
s_=open("../dekab.py",encoding="utf-8").read(); exec(s_[s_.index("from build123d"):s_.index("XF=5.75")])
def I(n): return import_step(n+".step")
Z=8.15; XS=(-30,-18,-6,6,18,30)
# --- лоток: паз у порожка заглушен, у хвоста два винта М2 х 8 сверху запирают плату
Lp=I("lotok_f"); t=I("lotok_f")
end=(t&kub(-40,40,365,366,-30,30)).solids()
for k in(1,2): 
    for q in end: t+=q.moved(Location((0,k,0)))
for s in(1,-1):
    a,b=sorted((s*28.6,s*31)); t+=kub(a,b,222,223.8,6.4,8.4)
    a,b=sorted((s*28.2,s*33)); t-=kub(a,b,362.6,368.1,9.9,18)
    t-=cz(.85,s*30.4,365.4,3.6,12)
out("lotok_g",t.clean())
out("vinty_platy",Compound([(cz(1,s*30.4,365.4,3.9,9.9)+cz(1.9,s*30.4,365.4,9.9,11.9)).solids()[0] for s in(1,-1)]))
# --- на плате: преобразователь D24V50F5 (20,3 x 17,8 x 8,9), предохранитель Littelfuse 154 (9,73 x 5,03 x 3,81), второй ESP32
d=[q for q in I("plata_detali").solids() if not(q.bounding_box().min.X>4 and q.bounding_box().min.Y>291)]
r=kub(5,25.32,292,309.78,Z+2,Z+3.6)+kub(9,20,296,307,Z+3.5,Z+8.9)
for x,y in((7,293.2),(9.5,293.2),(12,293.2),(18,293.2),(20.5,293.2),(23,293.2)): r+=cz(.35,x,y,Z,Z+2.1)
r-=cz(1.09,6.8,307.9,Z,Z+5); r-=cz(1.09,23.5,293.9,Z,Z+5) if 0 else cz(.01,0,0,0,1)
d+=r.solids(); d+=kub(-9,9,312.5,330.5,Z,Z+3.2).solids(); d+=kub(-6,6,330.4,334.8,Z,Z+.9).solids()
out("plata_detali2",Compound(d))
k=[]
for q in I("plata_kolodki3").solids():
    b=q.bounding_box()
    if abs(b.min.Y-342)<.1: q=(kub(-29,-19.27,341.5,346.53,Z,Z+3.81)).solids()[0]
    if abs(b.min.Y-275.2)<.1: q=kub(-5,5,275.2,281,Z,Z+4.25).solids()[0]
    k.append(q)
out("plata_kolodki4",Compound(k))
# --- окно верха деки: полочки под платку датчиков, платка, датчики, провода
b=I("deka05n")
for s in(1,-1):
    x0,x1=sorted((s*30.9,s*34.1)); b+=kub(x0,x1,274.5,281.7,17.95,21.05); b-=cz(.85,s*32.3,276.6,17,22)
out("deka05p",b.clean())
ZB=21.05; pl=kub(-33.7,33.7,274.9,281.3,ZB,ZB+1)
for s in(1,-1): pl-=cz(1.1,s*32.3,276.6,ZB-1,ZB+2)
out("str_sbor",pl)
out("vinty_sbor",Compound([(cz(1,s*32.3,276.6,ZB-3,ZB+1)+cz(1.8,s*32.3,276.6,ZB+1,ZB+2.3)).solids()[0] for s in(1,-1)]))
dt=kub(-3.1,.95,-1.1,2.1,3.55,5.0)+Compound([kub(-1.1+1.27*i-.2,-1.1+1.27*i+.2,-5.2,-1.05,4.1,4.5) for i in(-1,0,1)]).solids()
for i in(-1,0,1): dt+=kub(-1.1+1.27*i-.2,-1.1+1.27*i+.2,-5.4,-5.0,1.2,4.5)
out("str_datchik",dt)
def lom(P,dd):
    r=None
    for p,q in zip(P,P[1:]):
        v=Vector(*q)-Vector(*p); w=Plane(origin=p,z_dir=v.normalized()).location*extrude(Circle(dd/2),v.length)+Pos(*q)*Sphere(dd/2); r=w if r is None else r+w
    return r
W=[]
for i,x in enumerate(XS):
    g=[x-2,x,x+2]
    if i==0: g=[v+3 for v in g]
    if i==5: g=[v-3 for v in g]
    for j in(0,1,2):
        xs=x-1.1+1.27*(j-1); W+=lom([(xs,279.8,25.0),(xs,279.6,23.5),(g[j],279.6,22.9),(g[j],279.6,21.2)],.7).solids()
out("w_datchiki",Compound(W))
with BuildSketch(Plane.YZ.offset(-4)) as s:
    with BuildLine() as l: FilletPolyline((275.8,ZB),(275.8,17.0),(247,17.0),(247,14.6),(278,14.6),(278,12.4),radius=1.1)
    trace(l.line,line_width=1)
out("w_struny2",extrude(s.sketch,amount=8))
# --- переходник жгута на шлейф: двусторонний, верхний шлейф сверху, нижний снизу
p=kub(-23.5,2.5,93,108,-11.4,-10.4); out("w_perehod2",p)
f=I("w_shlejf")-kub(-40,10,90,112,-20,0); X0,X1=-23.1,2.3
f+=kub(X0,X1,102.5,112.6,-10.4,-9.4)+kub(X0,X1,102.5,112.6,-12.4,-11.4); out("w_shlejf2",f.clean())
v=I("w_stvol")-kub(-40,10,92.9,110,-11.42,-10.38); out("w_stvol2",v)
# --- винты струнных модулей: М3 x 8, головка на базе модуля
v=[]
for x in XS:
    for y in(203,367): v.append((cz(1.5,x,y,18.85,26.85)+cz(2.75,x,y,26.85,29.85)).solids()[0])
out("vinty_modulej",Compound(v))
