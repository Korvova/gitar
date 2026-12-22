from steklo import *
p=novoe(); G=max(p,key=lambda q:q.volume()); t=TM(G); t=trimesh.Trimesh(g(t.vertices),t.faces,process=True)
if t.volume<0: t.invert()
print('steklo',t.is_watertight,round(t.volume/1000,2),'was',round(psteklo('fara_steklo').volume/1000,2),len(t.split()))
t.export('fara_steklo_new.stl')
obs={'steklo':t,'verh':psteklo('fara_verh'),'niz':psteklo('fara_niz'),'bok':stp('bok_grif_f'),'provod':stp('w_fara'),'shtifty':stp('fara_shtifty')}
nm=['fara_chashki','fara_plata','fara_led','fara_linza_b','fara_linza_d','fara_kob','w_fara_v']
A={n:MM(stp(n)) for n in nm}; O_={k:MM(v) for k,v in obs.items()}
for i,n in enumerate(nm):
    for k,v in list(O_.items())+[(m,A[m]) for m in nm[i+1:]]:
        q=(A[n]^v); print(n,'x',k,'OVERLAP %.2f'%q.volume() if q.volume()>.01 else ('gap %.2f'%A[n].min_gap(v,3)))
z=MM(stp('zad_led')); print('zad x Edge',(z^MM(stl('Edge'))).volume())
for n in('bok_hvost_f','w_zad_l'): print('zad x',n,(z^MM(stp(n))).volume())
