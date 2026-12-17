"""List support candidates at the assembled position. This does not measure retention."""
exec(open('Assembly/check.py').read().split('report={}')[0].replace("if not k.startswith(('Cable','DRL'))","if not k.startswith('DRL')"))
report={}
for k,a in geo.items():
 if k.endswith('_L'):continue
 report[k]=[]
 for l,b in geo.items():
  if l==k or l.endswith('_L'):continue
  if np.any(bounds[k][0]>bounds[l][1]+.32) or np.any(bounds[l][0]>bounds[k][1]+.32):continue
  # closest triangle distance
  d=a.min_gap(b,.35)
  if d<.349:report[k].append([l,round(d,4)])
(p/'supports.json').write_text(json.dumps(report,indent=1))
for k,v in report.items():
 if not v or k.startswith(('Holder','Beam','Board','PCB','Seat','Edge','Glass','Mag630','Bond','Chips','Cable','Key2')):print(k,v[:7])
