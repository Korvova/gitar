from seclib import *
from build123d import *
s=I("pokupnoe_vint_motora_A"); L=[]
for q in s.solids():
    b=q.bounding_box(); print([round(v,1) for v in (*b.min,*b.max)]); L.append((b.min.Y,q))
L.sort(key=lambda t:t[0]); 
export_step(Compound([q for _,q in L[:4]]),"vinty_m1.step"); export_step(Compound([q for _,q in L[4:]]),"vinty_m2.step")
key=Pos(20.2,4.2+3,18.7)*Box(3.4,6,15.4)   # место короткого ключа: y 4.2.. в осях основания
import sys
print('ключ y',key.bounding_box().min.Y,key.bounding_box().max.Y)
st=I("stolbik_zad1").rotate(Axis((0,0,0),(0,0,1)),180).moved(Location((0,14,0))); print('столб2',st.bounding_box())
le=I("lenta_kolco"); le2=le.rotate(Axis((0,0,0),(0,0,1)),180).moved(Location((0,14,0)))
for n,b in dict(osn=I("osn6"),st2=st,le1=le,le2=le2).items():
    w=key&b; print(n, round(sum(x.volume for x in w.solids()),2) if w else 0)
b=(key&I("osn6")); 
print([ [round(v,1) for v in (*x.bounding_box().min,*x.bounding_box().max)] for x in (b.solids() if b else [])])
