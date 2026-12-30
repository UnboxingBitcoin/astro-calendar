import swisseph as swe, json, sys
from datetime import date, timedelta
swe.set_ephe_path('/home/user/ephe'); swe.set_sid_mode(swe.SIDM_LAHIRI)
B=[swe.SUN,swe.MOON,swe.MERCURY,swe.VENUS,swe.MARS,swe.JUPITER,swe.SATURN,swe.URANUS,swe.NEPTUNE,swe.PLUTO,swe.CHIRON,swe.MEAN_NODE]
DP=[4,4,4,4,4,2,2,2,2,2,2,2]
F=swe.FLG_SWIEPH|swe.FLG_SPEED
def row(d):
    j=swe.julday(d.year,d.month,d.day,0.0)
    r=[]
    for b,dp in zip(B,DP):
        x=swe.calc_ut(j,b,F)[0]; v=round(x[0],dp)
        if x[3]<0 and b!=swe.MEAN_NODE: v=-v if v!=0 else -0.0001
        r.append(v)
    r.append(round(swe.get_ayanamsa_ex_ut(j,swe.FLG_SWIEPH)[1],5))
    return r
def gen(a,b):
    d=a;out=[]
    while d<=b: out.append(row(d)); d+=timedelta(1)
    return out
mode=sys.argv[1]
if mode=='check':
    print(row(date(2029,11,13))); print(row(date(2023,11,12)))
else:
    a=date.fromisoformat(sys.argv[2]); b=date.fromisoformat(sys.argv[3])
    json.dump({'posStart':a.isoformat(),'pos':gen(a,b)},open(sys.argv[4],'w'),separators=(',',':'))
