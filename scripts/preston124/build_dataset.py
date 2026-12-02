"""Build the 124-species Preston 1873 phenology files in data/ from data/reference/preston_1873_tables_transcription.txt."""
import csv, json, re, math, datetime, os, statistics as st
HERE = os.path.dirname(os.path.abspath(__file__))
from collections import defaultdict
from scipy import stats
from parse_check import parse, pdate, num, YEARS, check
from modern_names import OVERRIDE

IA = 'https://archive.org/details/reportmarlborou01unkngoog/page/leaf{}/mode/1up'
M = json.load(open(os.path.join(HERE,'leaf_map.json')))
G = json.load(open(os.path.join(HERE,'gbif_match.json')))
MONTHS = ['Ja','Fe','Mr','Ap','My','Jn','Jl','Au','Se','Oc','No','De']
T = parse()
assert len(T) == 124

# value-level flags (table, year, field) -> (class, note)
DOUBT = {
 (2,1871,'rain'):'printed 0.04 but Preston\'s variation implies 0.06 (1871/1872 values may be transposed)',
 (2,1872,'rain'):'printed 0.06 but Preston\'s variation implies 0.04 (1871/1872 values may be transposed)',
 (13,1870,'date'):'printed Apr 14 (also in duration table) but Preston\'s variation and average fit Apr 4',
 (16,1871,'date'):'reads Feb 28 but variation fits Feb 26 (3/6/8 glyphs alike in scan)',
 (65,1865,'rain'):'printed 0.08 but variation implies 0.06',
 (76,1872,'temp'):'printed 44.7 (agrees with own variation) but four other tables give 45.7 for May 5 1872',
 (98,1871,'rain'):'printed 0.04 but variation implies 0.16',
 (101,1866,'rain'):'printed 0.15 but variation implies 0.11 (or a sign error)',
}
GLYPH = {
 (1,1865,'temp'):'3/8 glyph; read 37.3 from printed variation',
 (2,1871,'temp'):'3/8 glyph; read 43.6 from printed variation',
 (2,1870,'rain'):'3/8 glyph; read 0.03 from printed variation',
 (53,1869,'temp'):'3/8 glyph; read 41.6 from printed variation',
}
DUR_DOUBT = {(66,1870):'end Jun 18 or 13', (66,1872):'end Jun 18 or 13', (66,1873):'end Jun 18 or 13'}

def iso(y,m,d): return datetime.date(y,m,d).isoformat()
def doy(y,m,d): return (datetime.date(y,m,d)-datetime.date(y,1,1)).days+1
def ref(m,d): return 60 if (m==2 and d==29) else doy(1867,m,d)   # non-leap day number
def refdate(n): return datetime.date(1867,1,1)+datetime.timedelta(days=round(n)-1)
def f2c(f): return None if f is None else round((f-32)/1.8,2)
def parse_dur(s, y):
    if s in ('-',''): return None, None, ''
    parts = s.split('+'); a,b = parts[0].split('-')
    def one(x):
        x=x.rstrip('~!')
        if x=='_': return ''
        m=re.match(r'([A-Z][a-z])(\d+)',x); return iso(y, MONTHS.index(m.group(1))+1, int(m.group(2)))
    sec = []
    for p in parts[1:]:
        ab = p.split('-'); sec.append('/'.join(one(x) or 'open' for x in ab))
    return one(a), one(b), ' + '.join(sec)

# College monthly mean temperature (Glaisher-adopted mean, deg C)
mc = {}
for r in csv.DictReader(open(os.path.join(HERE,'..','..','data','marlborough_college_1865_1883_monthly.csv'), encoding='utf-8')):
    t = r.get('tmean_adopted_c') or r.get('tmean_maxmin_c')
    if t: mc[(int(r['year']), int(r['month']))] = float(t)

WIN = 60
def window_temp(y, end_ref):
    """Mean College temperature over the WIN days ending on non-leap day end_ref, weighted by days per month."""
    w = defaultdict(int)
    for k in range(WIN):
        n = end_ref - k
        yy = y if n >= 1 else y-1
        dt = refdate(n if n >= 1 else n+365)
        w[(yy, dt.month)] += 1
    num_ = sum(mc[k]*v for k,v in w.items() if k in mc); den = sum(v for k,v in w.items() if k in mc)
    missing = sum(v for k,v in w.items() if k not in mc)
    return (num_/den if den else None), missing

def fit(x, y):
    pairs = [(a,b) for a,b in zip(x,y) if a is not None and b is not None]
    if len(pairs) < 5: return None
    xs, ys = zip(*pairs); lr = stats.linregress(xs, ys); n=len(xs)
    tcrit = stats.t.ppf(0.975, n-2)
    return dict(slope=round(lr.slope,2), lo=round(lr.slope-tcrit*lr.stderr,2), hi=round(lr.slope+tcrit*lr.stderr,2),
                r=round(lr.rvalue,3), p=round(lr.pvalue,4), n=n)

obs, species, flags = [], [], []
for t in T:
    k = t['num']; r = t['raw']; leaf = M[str(k)][0]; page = leaf - 15
    ds = r['d'].split(); tt=r['t'].split(); rr=r['r'].split(); nn=r['n'].split()
    vv=r['v'].split(); vt=r['vt'].split(); vr=r['vr'].split(); vn=r['vn'].split(); uu=r['u'].split()
    g = G[str(k)]
    if k in OVERRIDE: mod, msrc, mnote = OVERRIDE[k]
    else: mod, msrc, mnote = g['accepted'], 'GBIF Backbone (%s %s match)' % (g['matchType'].lower(), g['status'].lower()), ''
    if k == 95: mnote = 'common name printed "Lamb\'s Lettuce"; the plant named is Hoary Plantain'
    al, ar = r['a'].split('|'); al = al.split(); ar = ar.split()
    am, ad, _ = pdate(al[0])
    rows = []
    for i, y in enumerate(YEARS):
        o = dict(table_no=k, page=page, ia_leaf=leaf, scan_url=IA.format(leaf), latin_name_as_printed=t['latin'],
                 common_name_as_printed=t['common'], modern_name=mod, year=y)
        if ds[i] == '-':
            o.update(first_flower_date='', month='', day='', doy='', preston_query=''); fv = [None]*3
        else:
            m, d, q = pdate(ds[i])
            o.update(first_flower_date=iso(y,m,d), month=m, day=d, doy=doy(y,m,d), preston_query='Y' if q else '')
        T6 = num(tt[i]) if ds[i] != '-' else None
        R6 = num(rr[i]) if ds[i] != '-' else None
        N6 = num(nn[i]) if ds[i] != '-' else None
        o.update(prev6wk_temp_f=T6 if T6 is not None else '', prev6wk_temp_c=f2c(T6) if T6 is not None else '',
                 prev6wk_rain_in_per_day=R6 if R6 is not None else '', prev6wk_rain_mm_per_day=round(R6*25.4,2) if R6 is not None else '',
                 prev6wk_rainy_days=int(N6) if N6 is not None else '')
        for nm, arr in (('printed_var_days', vv), ('printed_var_temp_f', vt), ('printed_var_rain_in', vr), ('printed_var_rainy_days', vn)):
            x = arr[i]; o[nm] = '' if x in ('-',) else num(x)
        if y >= 1869:
            s, e, sec = parse_dur(uu[y-1869], y); o['flowering_start'] = s or ''; o['flowering_end'] = e or ''; o['later_flowering'] = sec
        else: o['flowering_start'] = o['flowering_end'] = o['later_flowering'] = ''
        fl = []
        for f in ('date','temp','rain','raindays'):
            if (k,y,f) in DOUBT: fl.append(('doubtful', f, DOUBT[(k,y,f)]))
            if (k,y,f) in GLYPH: fl.append(('glyph_resolved', f, GLYPH[(k,y,f)]))
        if (k,y) in DUR_DOUBT: fl.append(('doubtful_duration', 'flowering_end', DUR_DOUBT[(k,y)]))
        if o['preston_query']: fl.append(('preston_query', 'date', 'Preston printed "?" before this date'))
        if ds[i] == '-': fl.append(('missing', 'all', 'no observation printed for this year'))
        o['flag'] = ';'.join(sorted(set(c for c,_,_ in fl))); o['flag_note'] = '; '.join(f'{f}: {n}' for c,f,n in fl)
        for c,f,n in fl: flags.append(dict(table_no=k, latin_name_as_printed=t['latin'], year=y, field=f, flag=c, note=n, page=page, ia_leaf=leaf))
        rows.append(o)
    # species level
    xn = [ref(o['month'],o['day']) if o['month'] else None for o in rows]
    good = [x for x in xn if x]; mean_ref = sum(good)/len(good)
    wt = []; miss=0
    for o in rows:
        w, ms = window_temp(o['year'], round(mean_ref)); miss += ms; o['college_window_temp_c'] = round(w,2) if w is not None else ''
        wt.append(w)
    f_col = fit(wt, [o['doy'] if o['doy']!='' else None for o in rows])
    f_p6 = fit([o['prev6wk_temp_c'] if o['prev6wk_temp_c']!='' else None for o in rows], [o['doy'] if o['doy']!='' else None for o in rows])
    obs += rows
    e, l, diff = ar[0], ar[1], int(ar[2])
    xs = [x for x in xn if x]
    notes = [v for kk,v in r.items() if kk=='x']
    win_start = refdate(round(mean_ref)-WIN+1 if round(mean_ref)-WIN+1>=1 else round(mean_ref)-WIN+1+365)
    sp = dict(table_no=k, page=page, ia_leaf=leaf, scan_url=IA.format(leaf), latin_name_as_printed=t['latin'], common_name_as_printed=t['common'],
              modern_name=mod, modern_name_source=msrc, modern_name_note=mnote, gbif_taxon_key=g.get('key'),
              n_years=len(xs), mean_first_flower=f"{refdate(mean_ref).day} {refdate(mean_ref):%b}", mean_first_flower_dayno=round(mean_ref,1),
              earliest_dayno=min(xs), latest_dayno=max(xs), range_days=max(xs)-min(xs),
              printed_average_date=al[0], printed_mean_temp_f=num(al[1]), printed_mean_rain_in=num(al[2]), printed_mean_rainy_days=num(al[3]),
              printed_earliest=e, printed_latest=l, printed_difference_days=diff,
              college_window=f"{win_start.day} {win_start:%b} to {refdate(mean_ref).day} {refdate(mean_ref):%b} ({WIN} days)",
              sens_college_days_per_c=f_col['slope'], sens_college_lo95=f_col['lo'], sens_college_hi95=f_col['hi'],
              r_college=f_col['r'], p_college=f_col['p'], n_college=f_col['n'],
              sens_prev6wk_days_per_c=f_p6['slope'], r_prev6wk=f_p6['r'], p_prev6wk=f_p6['p'],
              n_doubtful_values=sum(1 for o in rows if 'doubtful' in o['flag'].split(';')),
              n_preston_queries=sum(1 for o in rows if o['preston_query']),
              transcription_notes=' | '.join(notes), check_issues_remaining=' | '.join(check(t)))
    species.append(sp)
    for n in notes: flags.append(dict(table_no=k, latin_name_as_printed=t['latin'], year='', field='table', flag='note', note=n, page=page, ia_leaf=leaf))

# ranks
order = sorted(species, key=lambda s: s['sens_college_days_per_c'])
for i, s in enumerate(order, 1): s['rank_most_responsive'] = i

def wcsv(path, rows):
    with open(path, 'w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
D = os.path.join(HERE,'..','..','data')+'/'
wcsv(D+'preston_phenology_124_observations.csv', obs)
wcsv(D+'preston_phenology_124_species.csv', species)
wcsv(D+'preston_phenology_124_flags.csv', flags)

# headline stats
sl = [s['sens_college_days_per_c'] for s in species]
dn = [s['mean_first_flower_dayno'] for s in species]
lr = stats.linregress(dn, sl)
sig = [s for s in species if s['p_college'] < 0.05 and s['sens_college_days_per_c'] < 0]
def bucket(lo, hi):
    b = [s['sens_college_days_per_c'] for s in species if lo <= s['mean_first_flower_dayno'] < hi]
    return dict(n=len(b), median=round(st.median(b),1) if b else None)
summ = dict(
  n_species=len(species), n_observations=sum(1 for o in obs if o['doy']!=''), n_rows=len(obs),
  n_doubtful_values=sum(1 for o in obs if 'doubtful' in o['flag'].split(';')),
  n_doubtful_duration=sum(1 for o in obs if 'doubtful_duration' in o['flag']),
  n_preston_queries=sum(1 for o in obs if o['preston_query']),
  n_glyph_resolved=sum(1 for o in obs if 'glyph_resolved' in o['flag']),
  n_missing=sum(1 for o in obs if 'missing' in o['flag']),
  median_sens=round(st.median(sl),1), n_negative=sum(1 for x in sl if x<0), n_sig_negative=len(sig),
  n_sig_positive=sum(1 for s in species if s['p_college']<0.05 and s['sens_college_days_per_c']>0),
  sens_vs_season=dict(slope_per_day=round(lr.slope,3), r=round(lr.rvalue,3), p=round(lr.pvalue,5)),
  by_season=dict(jan_mar=bucket(0,91), apr=bucket(91,121), may=bucket(121,152), jun_on=bucket(152,400)),
  median_range_days=st.median(s['range_days'] for s in species),
)
json.dump(dict(summary=summ, species=species), open(D+'preston_phenology_124_summary.json','w'), indent=1, default=str)
print(json.dumps(summ, indent=1))
for s in order[:10]+order[-8:]:
    print(s['rank_most_responsive'], s['table_no'], s['common_name_as_printed'], s['mean_first_flower'], s['sens_college_days_per_c'], s['r_college'], s['p_college'], '| p6', s['sens_prev6wk_days_per_c'], s['r_prev6wk'])
