# 22.12: вход питания сбоку деки (нижний бок, у хвоста)
import os,math; os.chdir(os.path.dirname(os.path.abspath(__file__))+"/conv")
src=open("../dekab.py",encoding="utf-8").read(); exec(src[src.index("from build123d"):src.index("XF=5.75")])
def I(n): return import_step(n+".step")
A=math.degrees(math.atan2(-133.9+139.7,20)); O=(-136.85,450,-4)
# местные оси: x - наружу, y - вдоль кромки, z - вверх
L=Plane(origin=O,x_dir=(-math.cos(math.radians(A)),math.sin(math.radians(A)),0),z_dir=(0,0,1))
loc=lambda s: L.location*s
def plan(l,h,x0,x1,r): return Pos((x0+x1)/2,0,0)*(Rot(0,90,0)*extrude(RectangleRounded(h,l,r),x1-x0,both=False).moved(Location((0,0,-(x1-x0)/2))))
PS=14.5
# модуль USB-C PD (CH224K, 11 x 25,7): плата лежит вдоль -x, торец у планки, верх платы ZP
ZP=-1.6; XF_=-2.6; XB=XF_-25.7
b=I("bok_hvost")
b-=loc(plan(40.4,20.4,-2.6,6,4.2)); b-=loc(kub(XB-.3,0,-7.5,7.5,-6.2,8.7)); b-=loc(cx(4.5,0,0,-120,-20))
for s in (1,-1): b-=loc(cx(1.25,PS*s,0,-14,0))
out("bok_hvost_vh",b)
p=plan(40,20,-2.6,0,4)
p-=plan(9.5,3.8,-5,5,1.85); p-=plan(14,8,-1.5,5,3.2)
for s in (1,-1):
    p-=cx(1.7,PS*s,0,-5,5); p-=Pos(-.8,PS*s,0)*Rot(0,90,0)*Cone(1.7,3.4,1.7)
    y0,y1=sorted((s*5.7,s*7.2)); p+=kub(XB+1.5,-2.5,y0,y1,-5.8,1.5)      # щёчка
    y0,y1=sorted((s*4.7,s*7.2)); p+=kub(XB+1.5,-2.5,y0,y1,-5.8,ZP-1.7)  # полка под край платы
out("vhod_planka",loc(p))
out("vhod_modul",loc(kub(XB,XF_,-5.5,5.5,ZP-1.6,ZP)))
r=plan(8.94,3.16,XF_-6.3,XF_+1,1.5)-plan(8.3,2.5,XF_-5,3,1.2)+kub(XF_-4.5,XF_+.3,-3.3,3.3,-.35,.35)
out("vhod_razem",loc(r))
d=kub(-16.8,-9.2,-4.9,4.9,ZP,ZP+6.2); wh=[kub(-15.3+2.54*k,-14.3+2.54*k,-1.2,.6,ZP+6.2,ZP+7.2) for k in range(3)]
out("vhod_dip",loc(d)); out("vhod_dip_r",loc(Compound([q.solids()[0] for q in wh])))
k=kub(XB+.2,-18,-5.08,5.08,ZP,ZP+10)
for y in(-2.54,2.54): k-=cz(1.9,XB+5,y,ZP+4,ZP+11); k-=cx(1.4,y,ZP+3.6,XB-1,XB+7)
out("vhod_klemma",loc(k))
v=[]
for s in (1,-1): v.append((cx(1.5,PS*s,0,-11.8,-1.5)+Pos(-.85,PS*s,0)*Rot(0,90,0)*Cone(1.5,3.2,1.7)).solids()[0])
out("vhod_vinty",loc(Compound(v)))
def P(d): q=loc(Pos(-d,0,0)*Box(.1,.1,.1)).center(); return (q.X,q.Y,q.Z)
dk=(136.85-30)/math.cos(math.radians(A))
w=trub([P(19.4),P(dk),(-30,402,12.9),(-30,379,12.9),(-23.5,370.5,12),(-23.5,363.6,12)],3.6,3.5); out("w_pitanie",w)
k=I("deka10n"); k-=loc(cx(4.5,0,0,-125,-95))
for y in (383,394): k+=prizma_xz([(-33.4,2.8),(-25,11.2),(-25,15.8),(-26.8,15.8),(-26.8,13.2),(-28.7,11),(-33.4,11)],y,y+3)
out("deka10v",k.clean())
kol=I("plata_kolodki"); kol-=kub(17,30,355.9,365,8.1,16)
kol+=kub(-23,-12,356,363.8,8.15,15.15); kol+=kub(-29,-19,342,346,8.15,14.5); out("plata_kolodki2",Compound(kol.solids()))
