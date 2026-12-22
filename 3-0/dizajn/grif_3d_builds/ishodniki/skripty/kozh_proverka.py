from seclib import *
b=I("lotok_f"); print(len(b.solids()))
s=I("vinty_lotka").solids(); print(len(s))
export_step(Compound([q for q in s if q.center().X<0]),"vinty_lot_l.step"); export_step(Compound([q for q in s if q.center().X>0]),"vinty_lot_p.step")
o=I("osn6"); k=I("kozh09b"); kk=I("kozh10c")
kr=I("kron5"); m=I("pokupnoe_motor_A"); mB=m.moved(Location((-40.4,0,0))); 
print("kozh",k.bounding_box()); print(kk.bounding_box())
for ax in ((0,0,1),(0,-1,0)):
  for d in (0,1,2,4,8,14,20,26):
    q=k.moved(Location(tuple(a*d for a in ax))); r={}
    for n,t in dict(osn=o,mB=mB,mA=m,krA=kr.moved(Location((20.2,0,0))),krB=kr.moved(Location((-20.2,0,0)))).items():
        w=q&t; v=sum(x.volume for x in w.solids()) if w else 0
        if v>.05: r[n]=round(v,1)
    print(ax,d,r)
