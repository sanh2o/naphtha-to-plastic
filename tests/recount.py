"""Works the main figures out again from raw/, sharing no code with scripts/analyse.py."""
import json
from pathlib import Path
R=Path(__file__).resolve().parents[1]; raw=json.loads((R/'raw/comext.json').read_text()); more=json.loads((R/'raw/more.json').read_text()); D=json.loads((R/'web/data/study.json').read_text()); bad=[]
def price(codes,side,year):
    euros=hundred_kg=0
    for item in raw.values():
        if item['code'] not in codes: continue
        for month,(e,q) in ((k,v) for k,v in item['data'].get(side,{}).items() if None not in v):
            if month[:4]==year: euros+=e; hundred_kg+=q
    return euros/hundred_kg*10
def check(name,a,b,tol=0.6):
    if abs(a-b)>tol: bad.append((name,a,b))
PE={'390110','390120','390140'}
for y in map(str,range(2012,2027)):
    p=D['prices'][y]; check(y+' US PE',price(PE,'US|imp',y),p['us_pe']); check(y+' EU PE',price(PE,'INT|imp',y),p['eu_pe']); check(y+' ethylene',price({'290121'},'INT|imp',y),p['ethylene']); check(y+' naphtha',price({'27101211'},'EXT|imp',y),p['feed'])
cpi=more['hicp']['data']['v']
for y in map(str,range(2002,2027)):
    f=price({'27101211','27101111'},'EXT|imp',y); c2,c3,bd=(price({c},'INT|imp',y) for c in ('290121','290122','290124')); bz=price({'290220'},'EXT|imp',y)
    gap=(324*c2+168*c3+50*bd+104*bz+200*f-1000*f)/324; check(y+' gap',gap,D['margin'][y]['naphtha']['per_ethylene'])
    if y in cpi: check(y+' real gap',gap*cpi['2025']/cpi[y],D['margin'][y]['naphtha']['real'])
    if y>='2017': e=price({'290110'},'US|imp',y); check(y+' ethane gap',(803*c2+16*c3+23*bd+32*f-1000*e)/803,D['margin'][y]['ethane']['per_ethylene'])
print('recount','OK' if not bad else bad); raise SystemExit(bool(bad))
