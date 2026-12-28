"""Generate local dashboard copies from cleaned CSVs."""
import csv
import json
import shutil
from pathlib import Path

root = Path(__file__).resolve().parents[1]
out = root / 'local'
shutil.copytree(root / 'powerbi', out, dirs_exist_ok=True)
path = out / 'Sales.SemanticModel/model.bim'
model = json.loads(path.read_text())
data = {}
for table in model['model']['tables']:
    name = table['name']
    with (root / 'data/clean' / (name + '_clean.csv')).open(encoding='utf8') as f:
        rows = list(csv.DictReader(f))
    for r in rows:
        if name == 'Orders':
            del r['customer_name']
            r['Month'] = r['order_date'][:7]
        else:
            for key in ['amount','profit','quantity']:
                r[key] = int(r[key])
    data[name] = rows
    source = table['partitions'][0]['source']['expression']
    entries = ['    {' + ', '.join(map(json.dumps,r.values())) + '}' for r in rows]
    source[2:2] = [',\n'.join(entries)]
path.write_text(json.dumps(model,indent=2))
orders = {r['order_id']:r for r in data['Orders']}
joined = [{**orders[r['order_id']], **r} for r in data['Details']]
html = (out/'template.html').read_text(encoding='utf8')
(out/'Dashboard.html').write_text(html.replace('const data=[]','const data='+json.dumps(joined)),encoding='utf8')
