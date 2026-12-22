# 22.12: крышки пружин (по git AMS/Graphite) и два варианта подсветки струн
import os; os.chdir(os.path.dirname(os.path.abspath(__file__))+"/conv")
from build123d import *
def I(n): return import_step(n+".step")
def bx(x0,x1,y0,y1,z0,z1): return Pos((x0+x1)/2,(y0+y1)/2,(z0+z1)/2)*Box(x1-x0,y1-y0,z1-z0)
def out(n,s):
    c=Compound(s.solids()) if hasattr(s,"solids") else s; export_step(c,n+".step"); b=c.bounding_box(); print(n,len(c.solids()),"%.2f cm3"%(c.volume/1000),c.is_valid,[round(v,1) for v in(b.min.X,b.max.X,b.min.Y,b.max.Y,b.min.Z,b.max.Z)])
XS=(-30,-18,-6,6,18,30); Y0,Z0=285,23.85; HO=3.4  # ход струны вбок, принят
def W(s,sg):  # местные: y - вглубь крышки от середины струны
    if sg<0: s=mirror(s,Plane.XZ)
    return Pos(0,Y0,Z0)*s
def lom(P,d):
    r=None
    for p,q in zip(P,P[1:]):
        v=Vector(*q)-Vector(*p); b=Plane(origin=p,z_dir=v.normalized()).location*extrude(Circle(d/2),v.length)+Pos(*q)*Sphere(d/2); r=b if r is None else r+b
    return r
decks={-1:I("deka04n"),1:I("deka06")}
def krysh(sg):
    c=bx(-40,40,47.6,98.5,-1,22.8); c=chamfer(c.faces().sort_by(Axis.Z)[-1].edges(),1.2)
    c-=bx(-38,38,49.6,96.3,-1.1,20.2)
    for x in XS: c-=bx(x-1-HO-.3,x+1+HO+.3,47,50,-1.1,20.2)
    c-=bx(-36.3,36.3,47,50,-1.1,3.25)
    for x in(-31,31): c+=bx(x-4,x+4,88.4,96.5,-1,20.5)
    c+=bx(-38.2,33.2,53.4,55,16.3,20.5)                      # ребро под плату варианта Б
    c-=bx(-50,50,40,88,-1.1,0)                               # здесь дека ровная
    for x in(-31,31): c-=Pos(x,92.4,-1.1)*extrude(Circle(2.6),3.3+(0 if sg<0 else 0))
    c=W(c,sg); c-=bx(-60,60,150,376.5,10,Z0+.05) if True else 0
    return c-Pos(0,0,.1)*decks[sg] if sg>0 else c
for sg,n,d in((-1,"kr_strun_1","deka04m"),(1,"kr_strun_2","deka06m")):
    c=krysh(sg); out(n,c)
    b=decks[sg]; top=Z0-(0 if sg<0 else .3)
    for x in(-31,31): b-=Pos(x,Y0+sg*92.4,top-2.3)*extrude(Circle(2.6),6)
    b-=Pos(0,Y0+sg*92,10)*extrude(Circle(2.3),20); out(d,b)
    out("magnit_%s"%n[-1],Compound([q for x in(-31,31) for q in((Pos(x,Y0+sg*92.4,top-2.15)*extrude(Circle(2.5),2)).solids()+(Pos(x,Y0+sg*92.4,Z0+.15)*extrude(Circle(2.5),2)).solids())]))
# вариант А: отрезки ленты под струнами в желобах
R_={1:(5.2,55.2),-1:(8.8,58.8)}
for sg,k in((-1,1),(1,2)):
    a,b=R_[sg]; z=bx(-32.3,32.3,50.2,55.2,3.05,3.65); L=[]
    for x in XS:
        z+=bx(x-2.35,x+2.35,a,b,3.05,7.6)-bx(x-1.5,x+1.5,a-1,b+1,3.65,8); L.append(bx(x-1.35,x+1.35,a,b,3.65,5.15))
    out("zhelob_%d"%k,W(z,sg))
    e=b+1.6; ln=1.8*sg
    P=[(-30.5,e,4.5),(30.5,e,4.5)]; Q=[(ln,e,4.5),(ln,88.6,4.5),(0,92,4),(0,92,-14)]
    w=lom(P,1.6)+lom(Q,2)
    for x in XS: w+=lom([(x,e,4.5),(x,b-.2,4.5)],1)
    for x in(-30,-6,18): w+=lom([(x,a+.3,4.6),(x,a-.6,4.6),(x+12,a-.6,4.6),(x+12,a+.3,4.6)],.8)
    if sg<0: E_=[(0,193,9.85),(24.7,205,10.5),(24.7,228.8,10.5)]
    else: E_=[(0,377,9.85),(15,371,10.5),(15,363.5,10.5)]
    out("w_str_a%d"%k,W(w,sg)+lom([(0,Y0+sg*92,9.85)]+E_[1:],2))
# вариант Б: диоды в крышке против торца струны
for sg,k in((-1,1),(1,2)):
    out("str_plata_b%d"%k,W(bx(-34,34,52.35,53.35,16.3,20.1),sg))
    out("w_str_b%d"%k,W(lom([(33.95,54.1,18.9),(33.9,57,18.9),(8,60,18.9),(8,88,18.9),(1.2,92,16),(1.2,92,1)],1.4),sg))
out("str_kob",Compound([bx(-1.35,1.35,5.2,55.2,3.65,5.15).solids()[0],bx(-1.35,1.35,-58.8,-8.8,3.65,5.15).solids()[0]]))
out("str_led_b",Compound([bx(-1,1,51.45,52.35,16.5,18.5).solids()[0],bx(-1,1,-52.35,-51.45,16.5,18.5).solids()[0]]))
