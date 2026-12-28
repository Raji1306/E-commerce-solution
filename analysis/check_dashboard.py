from pathlib import Path
import csv,json,sqlite3,subprocess,re
from decimal import Decimal,ROUND_HALF_UP
root=Path(__file__).resolve().parents[1]
db=sqlite3.connect(root/'sql/sales.sqlite')
html=(root/'local/Dashboard.html').read_text()
script=html.split('<script>')[1].split('</script>')[0]
cols=['substr(order_date,1,7)','state','category','payment_mode']
cases=[['']*4]
for i,col in enumerate(cols):
 for v, in db.execute('select distinct '+col+' from orders join details using(order_id) order by 1'):
  row=['']*4
  row[i]=v
  cases.append(row)
cases.extend([['2018-12','','Electronics',''],['','Maharashtra','Electronics',''],['2018-01','Kerala','Furniture','UPI']])
js="""const f=Array.from({length:4},()=>({value:''})),els={'#board':{},'#scope':{},nav:{},section:{},main:{}},document={querySelector:k=>els[k],querySelectorAll:()=>f}
"""+script+'\nfor(const test of '+json.dumps(cases)+"""){
test.forEach((v,i)=>f[i].value=v)
draw()
console.log(JSON.stringify([...els.section.innerHTML.matchAll(/<strong>(.*?)<\\/strong>/g)].map(m=>m[1])))
}"""
results=subprocess.run(['node'],input=js,text=True,capture_output=True,check=True).stdout.splitlines()
assert len(results)==len(cases)
def two(n,d):return f"{(Decimal(n)/d).quantize(Decimal('.01'),rounding=ROUND_HALF_UP):,.2f}"
with (root/'docs/KPI_checks.csv').open('w',newline='') as fp:
 w=csv.writer(fp)
 w.writerow(['Month','State','Category','Payment','Sales','Profit','Margin','Orders','Average','Units','Preview vs SQLite'])
 for test,res in zip(cases,results):
  query='select sum(amount),sum(profit),count(distinct order_id),sum(quantity) from orders join details using(order_id) where 1'+''.join(' and '+k+'=?' for k,v in zip(cols,test) if v)
  s,p,n,u=db.execute(query,[v for v in test if v]).fetchone()
  expected=[f'{s:,}',f'{p:,}',two(100*p,s)+'%',str(n),two(s,n),f'{u:,}'] if n else ['—']*6
  actual=json.loads(res)
  assert expected==actual,(test,expected,actual)
  w.writerow(test+actual+['PASS'])
print(len(cases),'cases passed')
