"""From raw/ to results/results.json. Prices are trade value divided by weight (euros a tonne)."""
import json
from pathlib import Path
import numpy as np
R=Path(__file__).resolve().parents[1]; L=lambda p:json.loads((R/p).read_text())
d,m,Y=L('raw/comext.json'),L('raw/more.json'),L('config/yields.json')
d['feedall']={'data':{'EXT|imp':{**d['feed_old']['data']['EXT|imp'],**d['feed']['data']['EXT|imp']}}}
SRC=dict(feed=('feedall','EXT|imp'),ethane=('ethane_pure','US|imp'),ethylene=('ethylene','INT|imp'),propylene=('propylene','INT|imp'),butadiene=('butadiene','INT|imp'),aromatics=('benzene','EXT|imp'))
def pq(ks,s,p):
    v=q=0
    for k in ks:
        for t,x in d[k]['data'].get(s,{}).items():
            if t.startswith(p) and None not in x: v+=x[0]; q+=x[1]/10
    return (v/q if q else None, q)
P=lambda n,p: pq([SRC[n][0]],SRC[n][1],p)[0]
def spread(route,p,others=1.0):
    """Value of what a tonne of feed becomes, less the feed; hydrogen and methane are burned in the furnaces, so worth nothing here."""
    y=Y[route]; f=P('feed',p); c=P('feed' if route=='naphtha' else 'ethane',p); pr={k:P(k,p) for k in ('ethylene','propylene','butadiene','aromatics')}
    if c is None or f is None or None in pr.values(): return None
    v=sum(y[k]*pr[k] for k in pr)/1e3+y['others']/1e3*f*others
    return dict(feed=c,value=v,per_feed=v-c,per_ethylene=(v-c)/(y['ethylene']/1e3))
yrs=[str(y) for y in range(2002,2027)]; h=m['hicp']['data']['v']; real=lambda y,x: x*h['2025']/h[y] if y in h else x
PE=['hdpe','ldpe','lldpe']; out={'years':yrs}
out['margin']={y:{r:({k:round(v,1) for k,v in s.items()}|{'real':round(real(y,s['per_ethylene']),1)}) for r in ('naphtha','ethane') if (r=='naphtha' or int(y)>=2017) and (s:=spread(r,y))} for y in yrs}
out['others_test']={y:[round(spread('naphtha',y,o)['per_ethylene']) for o in (.7,1,1.2)] for y in ('2015','2016','2019','2025')}
out['prices']={y:{'feed':P('feed',y),'ethylene':P('ethylene',y),'us_hdpe':pq(['hdpe'],'US|imp',y)[0],'eu_hdpe':pq(['hdpe'],'INT|imp',y)[0],'us_pe':pq(PE,'US|imp',y)[0],'eu_pe':pq(PE,'INT|imp',y)[0],'us_pe_kt':pq(PE,'US|imp',y)[1]/1e3,'all_pe_kt':pq(PE,'EXT|imp',y)[1]/1e3,'exp_pe_kt':pq(PE,'EXT|exp',y)[1]/1e3,'us_ethane_kt':pq(['ethane_pure'],'US|imp',y)[1]/1e3} for y in yrs}
for v in out['prices'].values(): v.update({k:round(x,1) if x else None for k,x in v.items()})
mon=sorted(t for t in d['ethylene']['data']['INT|imp'] if t<='2026-09'); out['months']=mon
out['monthly']={'feed':[P('feed',t) and round(P('feed',t)) for t in mon],'ethylene':[round(P('ethylene',t)) for t in mon],'us_pe':[round(pq(PE,'US|imp',t)[0]) for t in mon],'eu_pe':[round(pq(PE,'INT|imp',t)[0]) for t in mon],'us_hdpe':[round(pq(['hdpe'],'US|imp',t)[0]) for t in mon]}
out['origins']={k[10:]:{y:[round(a['VALUE_IN_EUROS'][y]/q*10),round(q/1e4)] for y,q in a['QUANTITY_IN_100KG'].items() if q and a['VALUE_IN_EUROS'].get(y)} for k,v in m.items() if k.startswith('orig') and v for a in [v['data']] if a.get('QUANTITY_IN_100KG')}
out['output']={k:{y:round(v/1e9,2) for y,v in m['prod_'+k]['data']['PRODQNT'].items()} for k in ('ethylene','hdpe','pp')}
out['naphtha_feed']={y:round(v/1e3,1) for y,v in m['naphtha_feed']['data']['v'].items()}
own=m['prod_ethylene']['data']; out['price_check']={y:[round(own['OWNPRODVAL'][y]/own['OWNPRODQNT'][y]*1e3),round(P('ethylene',y))] for y in sorted(own['OWNPRODQNT'])}
# How fast does a change in naphtha reach ethylene and polyethylene traded inside the EU?
rng=np.random.default_rng(7)
def passthrough(y,x,K=6,B=2000,blk=12):
    dy,dx=np.diff(y),np.diff(x); n=len(dy); A=np.column_stack([np.ones(n-K)]+[dx[K-j:n-j] for j in range(K+1)]); z=dy[K:]
    f=lambda i: np.cumsum(np.linalg.lstsq(A[i],z[i],rcond=None)[0][1:]); N=len(z); bs=np.array([f(np.concatenate([np.arange(s,s+blk) for s in rng.integers(0,N-blk+1,N//blk+1)])[:N]) for _ in range(B)])
    return dict(cum=f(np.arange(N)).round(2).tolist(),lo=np.percentile(bs,2.5,0).round(2).tolist(),hi=np.percentile(bs,97.5,0).round(2).tolist(),n=N)
i0=mon.index('2012-01'); arr=lambda k:np.array(out['monthly'][k][i0:],float)
out['pass']={k:passthrough(arr(k),arr('feed')) for k in ('ethylene','eu_pe')}; a=mon.index('2020-01')-i0
out['pass_to_2019']={k:passthrough(arr(k)[:a],arr('feed')[:a]) for k in ('ethylene','eu_pe')}
(R/'results/results.json').write_text(json.dumps(out)+'\n')
if __name__=='__main__':
    for y in yrs: g=out['margin'][y]; p=out['prices'][y]; print(y,{r:(round(v['per_feed']),round(v['per_ethylene']),round(v['real'])) for r,v in g.items()},'| US PE',p['us_pe'],'EU PE',p['eu_pe'],'C2',p['ethylene'],f"{p['us_pe']/p['ethylene']:.2f}",'kt',p['us_pe_kt'],p['all_pe_kt'],p['exp_pe_kt'],'ethane',p['us_ethane_kt'])
    print(out['others_test'],out['price_check'],'\npass',out['pass'],'\nto 2019',out['pass_to_2019']); print({k:v.get('2025') for k,v in out['origins'].items()})
