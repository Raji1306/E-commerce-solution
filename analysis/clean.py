from pathlib import Path
from datetime import datetime
import csv
base = Path(__file__).resolve().parents[1] / 'data'
(base/'clean').mkdir(parents=True,exist_ok=True)
def read(path):
    with path.open(encoding='utf-8-sig', newline='') as f:
        return list(csv.reader(f))

tables = []
for name, header in [('Orders','order_id order_date customer_name state city'),
                     ('Details','order_id amount profit quantity category sub_category payment_mode')]:
    fields, *rows = read(base/'raw'/(name+'.csv'))
    assert len(fields)==len(header.split())
    assert all(len(r)==len(fields) and all(v.strip().lower() not in ('','null','na','n/a','nan') for v in r) for r in rows)
    assert len(set(map(tuple,rows)))==len(rows)
    clean = [[v.strip() for v in r] for r in rows]
    print(name,[(f,sum(v!=v.strip() for v in col)) for f,col in zip(fields,zip(*rows))])
    if name=='Orders':
        for r in clean:
            r[1]=datetime.strptime(r[1],'%d-%m-%Y').date().isoformat()
    else:
        print('Spelling corrections',sum(r[5]=='Hankerchief' for r in clean))
        for r in clean:
            if r[5]=='Hankerchief':
                r[5]='Handkerchief'
            assert int(r[3])>0
        print(set(r[6] for r in clean),set(r[4] for r in clean))
    assert len(set(map(tuple,clean)))==len(rows)
    out=base/'clean'/(name+'_clean.csv')
    with out.open('w',newline='',encoding='utf-8') as f:
        csv.writer(f).writerows([header.split()]+clean)
    assert read(out)==[header.split()]+clean
    tables.append(read(out)[1:])
o,d=tables
ids={r[0] for r in o}
assert len(ids)==len(o)==500 and ids=={r[0] for r in d} and len(d)==1500
assert [sum(int(r[i]) for r in d) for i in (1,2,3)]==[437771,36963,5615]
print('Mixed payment orders',sum(len({r[6] for r in d if r[0]==k})>1 for k in ids))
