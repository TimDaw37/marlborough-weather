"""Check each transcribed Preston table against his printed means, variations, earliest/latest dates and difference."""
import re,datetime,json,sys,os
MON={'Ja':1,'Fe':2,'Mr':3,'Ap':4,'My':5,'Jn':6,'Jl':7,'Au':8,'Se':9,'Oc':10,'No':11,'De':12}
YEARS=list(range(1865,1874))
def pdate(s,year=None):
    q=s.startswith('?'); s=s.lstrip('?').rstrip('!~')
    m=re.match(r'([A-Z][a-z])(\d+)$',s)
    return MON[m.group(1)],int(m.group(2)),q
def doy(y,m,d): return (datetime.date(y,m,d)-datetime.date(y,1,1)).days+1
def parse(path=os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'data', 'reference', 'preston_1873_tables_transcription.txt')):
    T=[];cur=None
    for line in open(path):
        line=line.rstrip('\n')
        if not line.strip() or line.startswith('#'): continue
        m=re.match(r'^(\d+)\|([^|]*)\|([^|]*)$',line)
        if m:
            cur={'num':int(m.group(1)),'latin':m.group(2),'common':m.group(3),'raw':{}};T.append(cur);continue
        k,v=line.split(':',1); cur['raw'][k.strip()]=v.strip()
    return T
def num(x):
    x=x.rstrip('!~')
    if x in('a','0'):return 0.0
    if x in('-','—'):return None
    return float(x)
def check(t):
    r=t['raw'];issues=[]
    ds=r['d'].split(); assert len(ds)==9,(t['num'],'d',len(ds))
    dates=[pdate(s) if s not in('-',) else None for s in ds]
    tt=[num(x) for x in r['t'].split()]; rr=[num(x) for x in r['r'].split()]; nn=[num(x) for x in r['n'].split()]
    vv=[num(x) for x in r['v'].split()]
    for nm,arr in (('t',tt),('r',rr),('n',nn),('v',vv)): 
        if len(arr)!=9: issues.append(f'{nm} has {len(arr)} values')
    a_left,a_right=r['a'].split('|')
    al=a_left.split(); ar=a_right.split()
    am,ad,_=pdate(al[0]); aT=num(al[1]); aR=num(al[2]); aN=num(al[3])
    e=ar[0]; l=ar[1]; diff=int(ar[2])
    # mean date
    d_true=[doy(y,m,d) if dt else None for y,dt in zip(YEARS,dates) for (m,d,q) in [dt or (0,0,0)]]
    # use non-leap reference doy for mean
    ref=lambda m,d: doy(1867,m,d) if not(m==2 and d==29) else 60
    dref=[ref(dt[0],dt[1]) if dt else None for dt in dates]
    good=[x for x in dref if x]
    mean=sum(good)/len(good)
    pm=ref(am,ad)
    if abs(mean-pm)>1.0: issues.append(f'mean date {mean:.1f} vs printed {al[0]}={pm}')
    for y,dt,dv in zip(YEARS,dates,vv):
        if dt is None or dv is None: continue
        true=doy(y,dt[0],dt[1])-doy(y,am,ad)
        prest=true-1 if (true<0 and dt[0]!=am) else true
        nl=ref(dt[0],dt[1])-ref(am,ad)  # Preston often ignores Feb 29 in leap years
        nlp=nl-1 if (nl<0 and dt[0]!=am) else nl
        if dv not in (true,prest,nl,nlp): issues.append(f'{y} dev printed {dv:+g}, true {true:+d}')
    def chk(arr,printed,nm,tol):
        g=[x for x in arr if x is not None]
        if not g: return
        mm=sum(g)/len(g)
        if abs(mm-printed)>tol: issues.append(f'{nm} mean {mm:.3f} vs printed {printed}')
    vt=[num(x) for x in r['vt'].split()]; vr=[num(x) for x in r['vr'].split()]; vn=[num(x) for x in r['vn'].split()]
    for nm,arr,dev,base,tol in (('temp',tt,vt,aT,0.051),('rain',rr,vr,aR,0.0101),('raindays',nn,vn,aN,0.51)):
        if len(dev)!=9: issues.append(f'{nm} dev has {len(dev)}'); continue
        for y,x,dv in zip(YEARS,arr,dev):
            if x is None or dv is None: continue
            if abs(x-(base+dv))>tol: issues.append(f'{nm} {y}: value {x} but mean {base}{dv:+g} = {base+dv:.2f}')
    # earliest/latest
    em,ed,_=pdate(e.split('/')[0])
    lm,ld,_=pdate(l.split('/')[0])
    mn=min(good); mx=max(good)
    if ref(em,ed)!=mn: issues.append(f'earliest printed {e} vs transcribed min')
    if ref(lm,ld)!=mx: issues.append(f'latest printed {l} vs transcribed max')
    tdiff=mx-mn; pdiff=tdiff+(1 if em!=lm else 0)
    if diff not in (tdiff,pdiff): issues.append(f'difference printed {diff} vs true {tdiff}')
    for nm,arr,lo,hi in (('t',tt,25,70),('r',rr,0,0.5),('n',nn,0,42)):
        for y,x in zip(YEARS,arr):
            if x is not None and not(lo<=x<=hi): issues.append(f'{nm} {y} implausible {x}')
    return issues
if __name__=='__main__':
    T=parse()
    for t in T:
        try: iss=check(t)
        except Exception as ex: iss=[f'PARSE ERROR {ex!r}']
        if iss or '-v' in sys.argv: print(t['num'],t['latin'],iss)
    print(len(T),'tables')
