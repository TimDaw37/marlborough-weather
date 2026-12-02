"""Check that tables sharing a year and date give the same six-week temperature, rainfall and rainy days."""
from parse_check import parse,pdate,num,YEARS
from collections import defaultdict
T=parse();G=defaultdict(list)
for t in T:
    r=t['raw'];ds=r['d'].split()
    tt=r['t'].split();rr=r['r'].split();nn=r['n'].split()
    for i,y in enumerate(YEARS):
        if ds[i]=='-':continue
        m,d,q=pdate(ds[i])
        G[(y,m,d)].append((t['num'],num(tt[i]),num(rr[i]),num(nn[i])))
bad=0
for k,v in sorted(G.items()):
    if len(v)<2:continue
    for j,nm in ((1,'t'),(2,'r'),(3,'n')):
        vals=set(x[j] for x in v)
        if len(vals)>1:
            bad+=1;print(k,nm,[(x[0],x[j]) for x in v])
print('groups',sum(1 for v in G.values() if len(v)>1),'conflicts',bad)
