# Builds home.json for the Krishna Mukh home page:
#  - nakshatra changes of every planet except the Moon (sidereal Lahiri)
#  - Shukla and Krishna Saptami start and end
#  - repeat gap (days) for every event kind, used for the highlight level
import swisseph as swe, json, re, sys, statistics
REPO=sys.argv[1]; EPHE=sys.argv[2]
swe.set_ephe_path(EPHE); swe.set_sid_mode(swe.SIDM_LAHIRI)
IST=5.5/24
J0=swe.julday(2023,11,12,0)-IST; J1=swe.julday(2041,1,1,0)-IST
FL=swe.FLG_SWIEPH|swe.FLG_SPEED
BOD={'Sun':swe.SUN,'Moon':swe.MOON,'Mercury':swe.MERCURY,'Venus':swe.VENUS,'Mars':swe.MARS,'Jupiter':swe.JUPITER,
     'Saturn':swe.SATURN,'Uranus':swe.URANUS,'Neptune':swe.NEPTUNE,'Pluto':swe.PLUTO,'Rahu':swe.MEAN_NODE}
def pos(n,j):
    if n=='Ketu': r=pos('Rahu',j); return ((r[0]+180)%360,r[1])
    x,_=swe.calc_ut(j,BOD[n],FL); return (x[0],x[3])
def ay(j): return swe.get_ayanamsa_ex_ut(j,swe.FLG_SWIEPH)[1]
def lon(n,j,z='s'): l=pos(n,j)[0]; return (l-ay(j))%360 if z=='s' else l
def wrap(a): return (a+180)%360-180
def roots(f,a,b,step):
    out=[];j=a;fa=f(j)
    while j<b:
        k=min(j+step,b);fk=f(k)
        if (fa<0)!=(fk<0) and abs(fa)<90 and abs(fk)<90:
            lo,hi,flo=j,k,fa
            for _ in range(50):
                m=(lo+hi)/2;fm=f(m)
                if (fm<0)==(flo<0): lo,flo=m,fm
                else: hi=m
            out.append((lo+hi)/2)
        j,fa=k,fk
    return out
def fmt(j):
    y,m,d,h=swe.revjul(j+IST+0.5/1440); hh=int(h); mm=int((h-hh)*60+1e-9)
    return f"{y:04d}-{m:02d}-{d:02d}",f"{hh:02d}:{mm:02d}"
NAK=[]
step={'Sun':0.5,'Mercury':0.25,'Venus':0.25,'Mars':0.5,'Rahu':2,'Ketu':2}
for p in ['Sun','Mercury','Venus','Mars','Jupiter','Saturn','Uranus','Neptune','Pluto','Rahu','Ketu']:
    st=step.get(p,1.0)
    for k in range(27):
        b=k*360/27
        for j in roots(lambda t: wrap(lon(p,t)-b), J0, J1, st):
            sp=pos(p,j)[1]; new=k if sp>0 else (k-1)%27
            d,h=fmt(j); NAK.append([round(j,5),d,h,p,new,1 if (sp<0 and p not in('Rahu','Ketu')) else 0])
    print(p,sum(1 for x in NAK if x[3]==p),file=sys.stderr)
NAK.sort()
SAP=[]
for b in (72,252):
    for j in roots(lambda t: wrap(lon('Moon',t,'t')-lon('Sun',t,'t')-b), J0, J1, 0.25):
        e=roots(lambda t: wrap(lon('Moon',t,'t')-lon('Sun',t,'t')-(b+12)), j, j+2, 0.05)[0]
        d,h=fmt(j); d2,h2=fmt(e)
        SAP.append([round(j,5),d,h,'S' if b==72 else 'K',round(e,5),d2,h2])
SAP.sort()
print('saptami',len(SAP),file=sys.stderr)
# ---- repeat gaps for conjunctions / oppositions: how many times each one happens 2023-2040 ----
s=open(REPO+'/index.html').read()
core=json.loads(re.search(r'<script id="d-data" type="application/json">(.*?)</script>',s,re.S).group(1))['ev']
fut=json.load(open(REPO+'/future.json'))['ev']
W0,W1=2460260.5,2466520.5   # 12 Nov 2023 .. 1 Jan 2041
by={}
for e in core+fut:
    if e['T']=='asp' and e['a'] in (0,180) and e['p']!='Moon' and e['q']!='Moon' and W0<=e['j']<W1:
        by.setdefault(f"{e['p']}|{e['q']}|{e['a']}",set()).add(round(e['j'],2))
MEAN={'Sun':365.256,'Mercury':365.256,'Venus':365.256,'Mars':686.98,'Jupiter':4332.59,'Saturn':10759.2,'Uranus':30688.5,
      'Neptune':60182.,'Pluto':90560.,'Chiron':18400.,'Rahu':-6798.38,'Ketu':-6798.38}
def theo(p,q):
    d=abs(1/MEAN[p]-1/MEAN[q]); return round(1/d,1) if d>1e-9 else None
GAP={}
names=list(MEAN)
for i,p in enumerate(names):
    for q in names[i+1:]:
        if p=='Rahu' and q=='Ketu': continue
        for a in (0,180):
            k=f"{p}|{q}|{a}"; n=len(by.get(k,()))
            if n>=3: GAP[k]=round((W1-W0)/n,1)
            else:
                t=theo(p,q)
                if t: GAP[k]=t
json.dump({'note':'Nakshatra changes (planets except Moon), Saptami tithis and repeat gaps for the home page. Swiss Ephemeris, Lahiri, mean node, IST.',
  'from':fmt(J0)[0],'to':'2040-12-31','nak':NAK,'sap':SAP,'gap':GAP},open(REPO+'/home.json','w'),separators=(',',':'))
for k in sorted(GAP,key=GAP.get): print(k,GAP[k],file=sys.stderr)
