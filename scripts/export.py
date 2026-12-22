"""results/results.json -> web/data/study.json (only what the page shows)."""
import json
from pathlib import Path
R=Path(__file__).resolve().parents[1]; d=json.loads((R/'results/results.json').read_text()); Y=json.loads((R/'config/yields.json').read_text())
i=d['months'].index('2012-01'); av=lambda k,ys:round(sum(d['output'][k][y] for y in ys)/len(ys),1)
out=dict(months=d['months'][i:],monthly={k:d['monthly'][k][i:] for k in('ethylene','us_pe','eu_pe')},prices={y:v for y,v in d['prices'].items() if y>='2012'},margin=d['margin'],yields={k:Y[k] for k in('naphtha','ethane')},
 origins=dict(sorted(((k,v['2025']) for k,v in d['origins'].items() if v.get('2025') and v['2025'][1]>=100),key=lambda x:-x[1][1])),
 output={'then':av('ethylene',('2006','2007','2008')),'now':av('ethylene',('2022','2023','2024'))},naphtha_feed={y:d['naphtha_feed'][y] for y in('2004','2024')},
 passed={k:{'mid':v['cum'][2],'lo':v['lo'][2],'hi':v['hi'][2]} for k,v in d['pass'].items()},others_test=d['others_test'],price_check=d['price_check'],eu_hdpe=d['prices']['2025']['eu_hdpe'],us_hdpe=d['prices']['2025']['us_hdpe'])
(R/'web/data/study.json').write_text(json.dumps(out,separators=(',',':'))+'\n')
