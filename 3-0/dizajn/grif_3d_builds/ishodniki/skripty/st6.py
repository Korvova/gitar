from steklo import *
XS=(-30,-18,-6,6,18,30)
def at(m,dx=0,dz=0):
    r=[]
    for x in XS: q=m.copy(); q.apply_translation([x+dx,285,23.85+dz]); r.append(MM(q))
    o=r[0]
    for q in r[1:]: o+=q
    return o
mod,pal,sko=[stp(n) for n in('str_modul','str_palka','str_skoba')]
N=['kr_strun_1','kr_strun_2','zhelob_1','zhelob_2','w_str_a1','w_str_a2','str_plata_b1','str_plata_b2','w_str_b1','w_str_b2','magnit_1','magnit_2']
A={n:MM(stp(n)) for n in N}
O_={n:MM(stp(n)) for n in('deka04m','deka05n','deka06m','plata','plata_detali','plata_kolodki3','deka09f','deka10v','lotok_f','w_struny','w_verh','w_motor_grifa','bok_grif_f')}
for sfx in('shema2_01',): O_[sfx]=MM(stp(sfx,SH))
A['kob']=at(stp('str_kob'));A['led']=at(stp('str_led_b'));N+=['kob','led']
O_['mod']=at(mod); O_['pal']=at(pal);O_['sko']=at(sko)
for k,(dx,dz) in{'pal+x':(3.4,0),'pal-x':(-3.4,0),'pal+z':(0,1),'pal-z':(0,-1)}.items(): O_[k]=at(pal,dx,dz); O_[k.replace('pal','sko')]=at(sko,dx,dz)
for i,n in enumerate(N):
    for k,v in list(O_.items())+[(m,A[m]) for m in N[i+1:]]:
        if A[n].min_gap(v,.5)<.5:
            q=(A[n]^v).volume(); print(n,'x',k,('OVERLAP %.2f'%q) if q>.02 else 'gap %.2f'%A[n].min_gap(v,.6), [round(t,1) for t in (A[n]^v).bounding_box()] if q>.02 else '')
print('скоба при -1:', 'min_gap pal±x krysh', [round(A[n].min_gap(O_[k],9),2) for n in N[:2] for k in('pal','pal+x','pal-x','pal+z')])
# датчик 49E: поле провода ленты
mu=2e-7
for nm,I_,r in(('лента А, 50 мм, вся струна на полную',.12,9e-3),('шина А под крышкой, 1,4 А',1.4,55e-3)): print(nm,'%.3f Гс, сигнал %.2f мВ при 1,8 мВ/Гс'%(mu*I_/r*1e4,mu*I_/r*1e4*1.8))
