"""Eurostat Comext, monthly EU27 trade value and weight by product. One polite request per product, saved as compact JSON in raw/comext.json"""
import json,sys,time,urllib.request,urllib.parse
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
R=Path(__file__).resolve().parents[1]; B='https://ec.europa.eu/eurostat/api/comext/dissemination/statistics/1.0/data/DS-045409?'
P={'naphtha_old':'27101115','naphtha':'27101215','ethane':'271119','ethylene':'290121','propylene':'290122','butadiene':'290124','benzene':'290220','ldpe':'390110','hdpe':'390120','lldpe':'390140','pp':'390210','pvc':'390410','pet':'390761','crude':'27090090','feed':'27101211','feed_old':'27101111','ethane_pure':'290110','propane':'271112'}
def get(kv):
    k,c=kv; q=[('format','JSON'),('lang','EN'),('freq','M'),('reporter','EU27_2020'),('product',c),('flow','1'),('flow','2'),('indicators','VALUE_IN_EUROS'),('indicators','QUANTITY_IN_100KG'),('sinceTimePeriod','2002-01')]+([('untilTimePeriod','2011-12')] if k.endswith('_old') else [])+[('partner',p) for p in ('EXT_EU27_2020','INT_EU27_2020','US')]
    for a in range(3):
        try: d=json.load(urllib.request.urlopen(urllib.request.Request(B+urllib.parse.urlencode(q),headers={'User-Agent':'Mozilla/5.0 (research script)'}),timeout=90)); break
        except Exception as e: print(k,a,e); time.sleep(5)
    else: return k,None
    ks=[list(d['dimension'][i]['category']['index']) for i in d['id']]; o={}
    for p,v in d['value'].items():
        p=int(p); x=[]
        for n in reversed([len(z) for z in ks]): p,r=divmod(p,n); x.insert(0,r)
        _,_,pa,_,fl,ind,t=[z[i] for z,i in zip(ks,x)]; o.setdefault(f"{pa.split('_')[0]}|{'imp' if fl=='1' else 'exp'}",{}).setdefault(t,[None,None])[0 if ind.startswith('VALUE') else 1]=v
    return k,dict(code=c,label=list(d['dimension']['product']['category']['label'].values())[0][:160],updated=d['updated'],data=o)
if __name__=='__main__':
    old=R/'raw/comext.json'; keep=json.loads(old.read_text()) if '--missing' in sys.argv and old.exists() else {}
    with ThreadPoolExecutor(3) as ex: out={**keep,**dict(ex.map(get,[(k,c) for k,c in P.items() if not keep.get(k)]))}
    (R/'raw').mkdir(exist_ok=True); (R/'raw/comext.json').write_text(json.dumps(out)+'\n')
    for k,v in out.items(): print(k,v and v['code'],v and {s:(len(x),min(x),max(x)) for s,x in v['data'].items()})
