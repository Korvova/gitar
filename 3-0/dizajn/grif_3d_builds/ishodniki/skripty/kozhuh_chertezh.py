# Кожухи моторов: бобышки ушли из кожуха на основание, кожух садится сверху и крепится сбоку потайными М2 x 6
from kozh_lib import *
def ext(pts,x0,x1): return extrude(Plane.YZ.offset(x0)*make_face(Polyline(*[(y,z) for y,z in pts],close=True)),x1-x0)
def extxz(pts,y0,y1): return extrude(Plane(origin=(0,y0,0),x_dir=(1,0,0),z_dir=(0,-1,0))*make_face(Polyline(*[(x,z) for x,z in pts],close=True)),-(y1-y0))
def con(x0,r0,x1,r1,y,z):   # конус/цилиндр вдоль x
    f=make_face(Polyline((x0,0),(x0,r0),(x1,r1),(x1,0),close=True)); return Pos(0,y,z)*revolve(f,Axis.X)
def con_y(y0,r0,y1,r1):  # вдоль y у торца
    f=make_face(Polyline((0,y0),(r0,y0),(r1,y1),(0,y1),close=True)); return Pos(TX,0,TZ)*revolve(f,Axis.Y)
VY=((-19.2,2.6),); PH=2.6       # винты: y, z; полуширина площадки кожуха
TX,TZ,TP,TS=0,3.6,-49.95,-49.65        # торец: ось винта x и z, площадка кожуха, столбик основания
XN,XV,XP=32.6,33.6,32.9                    # основание в нише; основание снаружи; площадка кожуха
o=one("osn6.step"); add=None
for s in (1,-1):
    b=extxz([(s*28.2,0.3),(s*XV,0.3),(s*XV,4.7),(s*28.9,4.7),(s*28.2,4.0)],-28.2,-10.2)
    for y,z in VY: b-=kub(*sorted((s*XN,s*40)),y-PH-.3,y+PH+.3,1.0,9)
    b+=kub(*sorted((s*29.5,s*33.3)),-27.1,-23.3,0,.5)+kub(*sorted((s*29.5,s*33.3)),-15.1,-11.3,0,.5)
    o=o+b+H(b)
for s in (1,-1):
    for y in (-25.2,-13.2): q=cz(1.25,s*31.4,y,-1,4.0); o=o-q-H(q)
    for y,z in VY:
        q=con(27,.8,34,.8,y,z); q=q if s>0 else mirror(q,Plane.YZ); o=o-q-H(q)
t_=kub(TX-1.8,TX+1.8,TS,-45.2,0.3,6.4)-con_y(-51,.8,-44.9,.8); o=o+t_+H(t_)
for _ in (1,): q=con_y(-51,.8,-45.7,.8); o=o-q-H(q)
o=o.clean(); print("osn7",len(o.solids()),o.is_valid,o.volume,bb(o)); 
def kozh(q):
    for s in (1,-1): q-=kub(*sorted((s*28.0,s*33.9)),-28.6,-9.0,0.9,16) 
    for s in (1,-1):
        for y,z in VY:
            q+=extxz([(s*34.2,1.2),(s*XP,1.2),(s*XP,7),(s*34.2,8.3)],y-PH,y+PH)
            h=con(30,1.1,40,1.1,y,z)+con(34.1,1.0,35.41,2.1,y,z); q-=(h if s>0 else mirror(h,Plane.YZ))
    q+=ext([(-50.9,1.0),(TP,1.0),(TP,6.9),(-50.9,7.85)],TX-1.8,TX+1.8); q-=con_y(-53,1.1,-49,1.1)+con_y(-52.16,2.1,-50.85,1.0)
    return q.clean()
def main():
    export_step(o,"osn7.step")
    a=one("kozh09b.step"); c=H(one("kozh10c.step"))
    for n,k0,m in (("kozh09d",a,0),("kozh10d",c,1)):
        k=kozh(k0); 
        ub=k0-k; print("ubrano",[bb(t) for t in ub.solids()])
        if m: k=H(k)
        print(n,len(k.solids()),k.is_valid,k.volume,bb(k)); export_step(k,n+".step")
    y,z=VY[0]; q=con(29.4,1.0,34.4,1.0,y,z)+con(34.2,1.0,35.35,1.9,y,z)
    export_step(q,"vint_kozh_p.step"); export_step(mirror(q,Plane.YZ),"vint_kozh_l.step")
    export_step(con_y(-52.1,1.9,-50.95,1.0)+con_y(-51.0,1.0,-46.15,1.0),"vint_kozh_t.step")
if __name__=="__main__": main()
