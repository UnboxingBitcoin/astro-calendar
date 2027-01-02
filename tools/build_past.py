# Trims the output of gen_events.py into past.json so it joins the rest of the site's data without overlap:
#   python tools/build_past.py RAW.json REPO_DIR
# - events: everything before the core file starts (meta.coreFrom); events on that first day are kept only if
#   the core file doesn't already have them
# - orb: only before the first perigee/apogee or perihelion/aphelion the core file lists for that body
# - nak, sap: before home.json starts
import json,re,sys
RAW,REPO=sys.argv[1],sys.argv[2]
raw=json.load(open(RAW))
s=open(REPO+'/index.html').read()
core=json.loads(re.search(r'<script id="d-data" type="application/json">(.*?)</script>',s,re.S).group(1))
cf=core['meta']['coreFrom']
key=lambda e:(e['T'],e.get('p'),e.get('q'),e.get('a'),e.get('z'),e.get('s'),e.get('x'),e.get('k'))
first=[e for e in core['ev'] if e['d']==cf]
def dup(e): return any(key(e)==key(c) and abs(c['j']-e['j'])<0.001 for c in first)
ev=[e for e in raw['ev'] if e['d']<cf or (e['d']==cf and not dup(e))]
start={}
for o in core['orb']: start.setdefault(o['p'],o['j'])
orb=[o for o in raw['orb'] if o['j']<start.get(o['p'],9e9)-1]
home=json.load(open(REPO+'/home.json'))
nak=[r for r in raw['nak'] if r[1]<home['from']]; sap=[r for r in raw['sap'] if r[1]<home['from']]
to=max(e['d'] for e in ev)
out={'note':'Krishna Mukh: every event from '+raw['from']+' up to where the main data file starts ('+cf+'), same layout as the events in index.html and future.json. See DATA.md. Swiss Ephemeris, Lahiri ayanamsa, mean node, times IST.',
     'from':raw['from'],'to':to,'ev':ev,'orb':orb,'nak':nak,'sap':sap}
json.dump(out,open(REPO+'/past.json','w'),separators=(',',':'))
print('ev',len(ev),'dropped on first day',sum(1 for e in raw['ev'] if e['d']==cf)-sum(1 for e in ev if e['d']==cf),'orb',len(orb),'nak',len(nak),'sap',len(sap),file=sys.stderr)
