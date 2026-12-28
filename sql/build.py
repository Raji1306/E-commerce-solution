import sqlite3,csv
from pathlib import Path
p=Path(__file__).resolve().parent
db=sqlite3.connect(':memory:')
db.executescript("""
PRAGMA foreign_keys=ON;
CREATE TABLE orders(order_id TEXT PRIMARY KEY, order_date TEXT, customer_name TEXT,state TEXT,city TEXT);
CREATE TABLE details(order_id TEXT REFERENCES orders(order_id),amount INTEGER,profit INTEGER,quantity INTEGER,category TEXT,sub_category TEXT,payment_mode TEXT);
""")
for table in ['orders','details']:
    with (p.parent/'data/clean'/f'{table.title()}_clean.csv').open() as f:
        rows=csv.reader(f)
        fields=next(rows)
        assert fields==[r[1] for r in db.execute(f'pragma table_info({table})')]
        db.executemany(f"INSERT INTO {table} VALUES ({','.join('?'*len(fields))})",rows)
db.commit()
assert db.execute('SELECT count(*) FROM orders').fetchone()==(500,)
(p/'results').mkdir(exist_ok=True)
for n,q in zip(['00_checks','01_months','02_categories','03_losses','04_states','05a_lines','05b_orders','06_loss_rate'],(p/'analysis.sql').read_text().split(';')):
    c=db.execute(q)
    rows=c.fetchall()
    print(n,rows[:3] if n=='03_losses' else rows)
    if n=='00_checks': assert rows[0][:5]==(1500,500,437771,36963,5615)
    if n=='05b_orders': assert sum(r[1] for r in rows)==500 and sum(r[2] for r in rows)==437771
    with (p/'results'/f'{n}.csv').open('w',newline='') as f:
        csv.writer(f).writerows([[v[0] for v in c.description]]+rows)
out=sqlite3.connect(p/'sales.sqlite')
db.backup(out)
out.close()
