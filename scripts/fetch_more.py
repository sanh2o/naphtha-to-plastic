"""Eurostat: factory sales (PRODCOM), consumer prices, naphtha used as chemical feed, and polyethylene imports by origin. Saved in raw/more.json"""
import json,time,urllib.request,urllib.parse
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
R=Path(__file__).resolve().parents[1]; E='https://ec.europa.eu/eurostat/api/'; C=E+'comext/dissemination/statistics/1.0/data/'; D=E+'dissemination/statistics/1.0/data/'; EU='EU27_2020'
ORIG=['US','SA','KR','RU','AE','EG','QA','GB','NO','TR','CN','IN','BR','RS']
J={'prod_'+k:(C+'DS-059358',dict(freq='A',reporter=EU,product=c)) for k,c in {'ethylene':'20141130','hdpe':'20161050','ldpe_l':'20161035','ldpe_o':'20161039','pp':'20165130'}.items()}
J|={'hicp':(D+'prc_hicp_aind',dict(unit='INX_A_AVG',coicop='CP00',geo='EA')),'naphtha_feed':(D+'nrg_cb_oil',dict(nrg_bal='FC_IND_CPC_NE',siec='O4640',unit='THS_T',geo=EU)),'lpg_feed':(D+'nrg_cb_oil',dict(nrg_bal='FC_IND_CPC_NE',siec='O4630',unit='THS_T',geo=EU))}
J|={f'orig_{k}_{o}':(C+'DS-045409',dict(freq='A',reporter=EU,partner=o,product=c,flow='1',sinceTimePeriod='2010')) for k,c in {'hdpe':'390120'}.items() for o in ORIG}
def get(kv):
    k,(u,q)=kv; url=u+'?'+urllib.parse.urlencode(dict(format='JSON',lang='EN',**q))
    for a in range(3):
        try: d=json.load(urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'Mozilla/5.0 (research script)'}),timeout=45)); break
        except Exception as e: err=repr(e)[:80]; time.sleep(3)
    else: print('FAILED',k,err); return k,None
    if 'id' not in d: print('EMPTY',k,str(d)[:120]); return k,None
    ks=[list(d['dimension'][i]['category']['index']) for i in d['id']]; n=len(ks[-1]); o={}
    for p,v in d['value'].items():
        p=int(p); t=ks[-1][p%n]; i=ks[-2][(p//n)%len(ks[-2])]; o.setdefault(i if 'indicators' in d['id'] else 'v',{})[t]=v
    return k,dict(updated=d.get('updated'),url=url,data=o)
if __name__=='__main__':
    with ThreadPoolExecutor(3) as ex: out=dict(ex.map(get,J.items()))
    (R/'raw/more.json').write_text(json.dumps(out)+'\n')
