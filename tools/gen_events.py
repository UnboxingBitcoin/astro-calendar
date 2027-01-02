# Builds the full event list for a date range, in the same format as the events in index.html and future.json.
#   python tools/gen_events.py FROM TO OUT.json EPHE_DIR      (FROM, TO = IST dates, both included)
# Events (one JSON object each, sorted by time):
#   ing  sign change, sidereal (z='s', Lahiri) and tropical (z='t'), every body; r = moving backwards
#   stn  station retrograde (r=True) or direct, Mercury to Pluto and Chiron
#   asp  exact aspect: planets all five (0 60 90 120 180), Moon 0/90/180, Rahu and Ketu conjunction only
#   lun  New and Full Moon (lt/ls = the Moon's longitude)
#   ecl  solar and lunar eclipses at greatest eclipse
# plus 'orb' (Moon perigee/apogee, Mercury/Venus/Mars/Earth perihelion/aphelion), 'nak' and 'sap' rows in the
# home.json layout.  Swiss Ephemeris files, geocentric apparent positions, mean node, times IST, j = Julian day UT.
import swisseph as swe, json, sys, math
from datetime import date, timedelta
A=sys.argv
D0=date.fromisoformat(A[1]); D1=date.fromisoformat(A[2]); OUT=A[3]; EPHE=A[4] if len(A)>4 else '/home/user/ephe'
swe.set_ephe_path(EPHE); swe.set_sid_mode(swe.SIDM_LAHIRI)
IST=5.5/24
J0=swe.julday(D0.year,D0.month,D0.day,0)-IST
J1=swe.julday(D1.year,D1.month,D1.day,0)-IST+1
FL=swe.FLG_SWIEPH|swe.FLG_SPEED
ORDER=['Moon','Sun','Mercury','Venus','Mars','Jupiter','Saturn','Uranus','Neptune','Pluto','Chiron','Rahu','Ketu']
BID={'Sun':swe.SUN,'Moon':swe.MOON,'Mercury':swe.MERCURY,'Venus':swe.VENUS,'Mars':swe.MARS,'Jupiter':swe.JUPITER,
     'Saturn':swe.SATURN,'Uranus':swe.URANUS,'Neptune':swe.NEPTUNE,'Pluto':swe.PLUTO,'Chiron':swe.CHIRON,'Rahu':swe.MEAN_NODE}
NODE=('Rahu','Ketu')
def calc(b,j):
    if b=='Ketu': x=calc('Rahu',j); return ((x[0]+180)%360,x[1],x[2])
    x=swe.calc_ut(j,BID[b],FL)[0]; return (x[0],x[3],x[2])
def ay(j): return swe.get_ayanamsa_ex_ut(j,swe.FLG_SWIEPH)[1]
def wrap(a): return (a+180)%360-180
def fmt(j):
    y,m,d,h=swe.revjul(j+IST+0.5/1440); hh=int(h); mm=int((h-hh)*60+1e-9)
    return f"{y:04d}-{m:02d}-{d:02d}",f"{hh:02d}:{mm:02d}"
def bis(f,lo,hi,n=60):
    flo=f(lo)
    for _ in range(n):
        m=(lo+hi)/2;fm=f(m)
        if (fm<0)==(flo<0): lo,flo=m,fm
        else: hi=m
    return (lo+hi)/2
# ---- grid of positions every STEP days ----
STEP=1/48
N=int(math.ceil((J1-J0)/STEP))+1
T=[J0+i*STEP for i in range(N)]
G={b:[calc(b,t) for t in T] for b in ORDER if b!='Ketu'}
G['Ketu']=[((x[0]+180)%360,x[1],x[2]) for x in G['Rahu']]
AY=[ay(t) for t in T]
print('grid',N,file=sys.stderr)
EV=[]
def stamp(e,j):
    d,h=fmt(j); e['j']=round(j,5); e['d']=d; e['h']=h; return e
def lonz(b,j,z): l=calc(b,j)[0]; return (l-ay(j))%360 if z=='s' else l
# ---- sign changes ----
for b in ORDER:
    for z in ('t','s'):
        L=[(G[b][i][0]-(AY[i] if z=='s' else 0))%360 for i in range(N)]
        for i in range(N-1):
            s0=int(L[i]//30); s1=int(L[i+1]//30)
            if s0==s1: continue
            # boundary crossed: the one nearest both samples
            fwd=wrap(L[i+1]-L[i])>0
            bd=(s1*30) if fwd else (s0*30)
            j=bis(lambda t: wrap(lonz(b,t,z)-bd), T[i], T[i+1])
            sp=calc(b,j)[1]; new=int(((bd+(1e-6 if fwd else -1e-6))%360)//30)
            EV.append(stamp({'T':'ing','p':b,'z':z,'s':new,'r':True if b in NODE else bool(sp<0)},j))
print('ing',sum(e['T']=='ing' for e in EV),file=sys.stderr)
# ---- stations ----
for b in ['Mercury','Venus','Mars','Jupiter','Saturn','Uranus','Neptune','Pluto','Chiron']:
    V=[x[1] for x in G[b]]
    for i in range(N-1):
        if (V[i]<0)!=(V[i+1]<0):
            j=bis(lambda t: calc(b,t)[1], T[i], T[i+1]); lt=calc(b,j)[0]
            EV.append(stamp({'T':'stn','p':b,'r':V[i+1]<0,'lt':round(lt,3),'ls':round((lt-ay(j))%360,3)},j))
print('stn',sum(e['T']=='stn' for e in EV),file=sys.stderr)
# ---- aspects ----
def angles(p,q):
    if p in NODE and q in NODE: return []
    if p in NODE or q in NODE: return [0]
    if p=='Moon' or q=='Moon': return [0,90,180]
    return [0,60,90,120,180]
for i,p in enumerate(ORDER):
    for q in ORDER[i+1:]:
        for a in angles(p,q):
            for tgt in ((a,) if a in (0,180) else (a,-a)):
                F=[wrap(G[p][k][0]-G[q][k][0]-tgt) for k in range(N)]
                for k in range(N-1):
                    if (F[k]<0)!=(F[k+1]<0) and abs(F[k])<90 and abs(F[k+1])<90:
                        j=bis(lambda t: wrap(calc(p,t)[0]-calc(q,t)[0]-tgt), T[k], T[k+1])
                        xp=calc(p,j); xq=calc(q,j); A_=ay(j)
                        EV.append(stamp({'T':'asp','p':p,'q':q,'a':a,'lt':round(xp[0],3),'ls':round((xp[0]-A_)%360,3),
                            'lt2':round(xq[0],3),'ls2':round((xq[0]-A_)%360,3),'r':True if p in NODE else bool(xp[1]<0),
                            'r2':True if q in NODE else bool(xq[1]<0)},j))
print('asp',sum(e['T']=='asp' for e in EV),file=sys.stderr)
# ---- new and full moons ----
for x,tgt in (('New',0),('Full',180)):
    F=[wrap(G['Moon'][k][0]-G['Sun'][k][0]-tgt) for k in range(N)]
    for k in range(N-1):
        if (F[k]<0)!=(F[k+1]<0) and abs(F[k])<90 and abs(F[k+1])<90:
            j=bis(lambda t: wrap(calc('Moon',t)[0]-calc('Sun',t)[0]-tgt), T[k], T[k+1]); lt=calc('Moon',j)[0]
            EV.append(stamp({'T':'lun','x':x,'lt':round(lt,3),'ls':round((lt-ay(j))%360,3)},j))
# ---- eclipses ----
def ekind(f,lunar):
    if lunar: return 'Total' if f&swe.ECL_TOTAL else 'Partial' if f&swe.ECL_PARTIAL else 'Penumbral'
    if f&swe.ECL_ANNULAR_TOTAL: return 'Hybrid'
    return 'Total' if f&swe.ECL_TOTAL else 'Annular' if f&swe.ECL_ANNULAR else 'Partial'
for lunar in (False,True):
    j=J0-40
    while True:
        r,tr=(swe.lun_eclipse_when(j,swe.FLG_SWIEPH,0) if lunar else swe.sol_eclipse_when_glob(j,swe.FLG_SWIEPH,0))
        g=tr[0]
        if g>=J1: break
        if g>=J0:
            lt=calc('Moon' if lunar else 'Sun',g)[0]    # lunar: the Moon's longitude, solar: the Sun's
            EV.append(stamp({'T':'ecl','x':'Lunar' if lunar else 'Solar','k':ekind(r,lunar),'lt':round(lt,3),'ls':round((lt-ay(g))%360,3)},g))
        j=g+20
KEYS={'ing':['T','p','z','s','r','j','d','h'],'stn':['T','p','r','j','lt','ls','d','h'],
      'asp':['T','p','q','a','j','lt','ls','lt2','ls2','r','r2','d','h'],'lun':['T','x','j','lt','ls','d','h'],'ecl':['T','x','k','j','lt','ls','d','h']}
EV=[{k:e[k] for k in KEYS[e['T']]} for e in EV]
EV.sort(key=lambda e:(e['j'],e['T'],e.get('p',''),e.get('q',''),e.get('z','')))
# ---- Moon perigee/apogee and perihelion/aphelion ----
ORB=[]
# exact moment = where the distance stops growing or shrinking (distance speed = 0)
def dspd(b,j):
    if b=='Moon': return swe.calc_ut(j,swe.MOON,FL)[0][5]
    return swe.calc_ut(j,swe.EARTH if b=='Earth' else BID[b],FL|swe.FLG_HELCTR)[0][5]
def dist(b,j):
    if b=='Moon': return swe.calc_ut(j,swe.MOON,FL)[0][2]
    return swe.calc_ut(j,swe.EARTH if b=='Earth' else BID[b],FL|swe.FLG_HELCTR)[0][2]
for b,st in (('Moon',0.25),('Mercury',1),('Venus',2),('Earth',3),('Mars',4)):
    t=J0-3*st; v0=dspd(b,t)
    while t<J1+3*st:
        v1=dspd(b,t+st)
        if (v0<0)!=(v1<0):
            j=bis(lambda x: dspd(b,x), t, t+st); mx=v0>0
            if J0<=j<J1:
                d,h=fmt(j)
                if b=='Moon': ORB.append({'p':b,'k':'Apogee' if mx else 'Perigee','d':d,'h':h,'j':round(j,4),'km':round(dist(b,j)*149597870.7)})
                else: ORB.append({'p':b,'k':'Aphelion' if mx else 'Perihelion','d':d,'h':h,'j':round(j,4),'r':round(dist(b,j),5)})
        t+=st; v0=v1
ORB.sort(key=lambda o:o['j'])
print('orb',len(ORB),file=sys.stderr)
# ---- nakshatra changes (not the Moon) and Saptami, as in tools/gen_home.py ----
NAK=[]
for b in ['Sun','Mercury','Venus','Mars','Jupiter','Saturn','Uranus','Neptune','Pluto','Rahu','Ketu']:
    Ls=[(G[b][i][0]-AY[i])%360 for i in range(N)]
    for i in range(N-1):
        k0=int(Ls[i]//(360/27)); k1=int(Ls[i+1]//(360/27))
        if k0==k1: continue
        fwd=wrap(Ls[i+1]-Ls[i])>0
        kb=k1 if fwd else k0; bd=kb*360/27
        j=bis(lambda t: wrap(lonz(b,t,'s')-bd), T[i], T[i+1]); sp=calc(b,j)[1]
        new=kb if sp>0 else (kb-1)%27
        d,h=fmt(j); NAK.append([round(j,5),d,h,b,new,1 if (sp<0 and b not in NODE) else 0])
NAK.sort()
SAP=[]
for bb in (72,252):
    F=[wrap(G['Moon'][k][0]-G['Sun'][k][0]-bb) for k in range(N)]
    for k in range(N-1):
        if (F[k]<0)!=(F[k+1]<0) and abs(F[k])<90 and abs(F[k+1])<90:
            j=bis(lambda t: wrap(calc('Moon',t)[0]-calc('Sun',t)[0]-bb), T[k], T[k+1])
            lo=j;hi=j+2
            e=bis(lambda t: wrap(calc('Moon',t)[0]-calc('Sun',t)[0]-(bb+12)), j, j+2)
            d,h=fmt(j); d2,h2=fmt(e)
            SAP.append([round(j,5),d,h,'S' if bb==72 else 'K',round(e,5),d2,h2])
SAP.sort()
json.dump({'note':'Every event from '+A[1]+' to '+A[2]+' (IST), same layout as the events in index.html and future.json; see DATA.md. Swiss Ephemeris, Lahiri ayanamsa, mean node.',
  'from':A[1],'to':A[2],'ev':EV,'orb':ORB,'nak':NAK,'sap':SAP},open(OUT,'w'),separators=(',',':'))
print('total ev',len(EV),'nak',len(NAK),'sap',len(SAP),file=sys.stderr)
