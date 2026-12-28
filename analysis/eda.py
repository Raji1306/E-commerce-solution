from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

root = Path(__file__).resolve().parents[1]
out = root/'analysis/day4'
out.mkdir(exist_ok=True)
orders = pd.read_csv(root/'data/clean/Orders_clean.csv',parse_dates=['order_date'])
lines = pd.read_csv(root/'data/clean/Details_clean.csv')
df = lines.merge(orders,on='order_id',validate='many_to_one')
df['month'] = df.order_date.dt.strftime('%Y-%m')
assert (len(df),df.order_id.nunique(),df.amount.sum(),df.profit.sum(),df.quantity.sum()) == (1500,500,437771,36963,5615)
assert (df.groupby('order_id').profit.sum()<0).sum()==169

# Calculate margins from group totals, so large and small transactions carry the right weight.
def summary(key):
    t = df.groupby(key).agg(sales=('amount','sum'),profit=('profit','sum'),lines=('amount','size'))
    t['margin_pct'] = (100*t.profit/t.sales).round(2)
    t.to_csv(out/f'{key}.csv')
    return t

m = summary('month')
p = summary('payment_mode').sort_values('margin_pct')
sub = summary('sub_category').sort_values('profit')
cat = summary('category')
for table,source in [(m,'01_months'),(p,'05a_lines'),(cat,'02_categories')]:
    ref = pd.read_csv(root/f'sql/results/{source}.csv',index_col=0)
    assert table[['sales','profit']].sort_index().equals(ref[['sales','profit']].sort_index())

# Separate the contribution of each product category to the December decline.
trend = df.pivot_table(index='month',columns='category',values='profit',aggfunc='sum',fill_value=0)
trend.to_csv(out/'monthly_category_profit.csv')
print(trend,trend.diff().iloc[-1])
print(df[df.month=='2018-12'].groupby('order_id').profit.sum().nsmallest(4))
print(p)
baskets=df.groupby(['month','order_id']).agg(sales=('amount','sum'),profit=('profit','sum'))
dec=baskets.loc['2018-12'].sort_values('profit')
dec.to_csv(out/'december_orders.csv')
assert dec.iloc[2:].profit.sum()==55
sns.set_theme(style='whitegrid')
navy,teal,red='#183554','#087D76','#B74232'
fig,axes=plt.subplots(2,2,figsize=(14,8),layout='constrained')
a,b,c,d=axes.flat
fig.suptitle('E-commerce performance   /   2018',fontsize=20,color=navy,weight='bold')
months=pd.to_datetime(m.index).strftime('%b')
a.plot(months,m.sales,color=navy,marker='o')
a.set_ylim(0,70000)
b.bar(months,m.profit,color=[teal if x>=0 else red for x in m.profit])
b.axhline(0,color=navy,lw=1)
c.bar_label(c.barh(p.index,p.margin_pct,color=teal),fmt='%.2f%%',padding=5)
c.set_xlim(0,18)
loss=sub[sub.profit<0]
d.bar_label(d.barh(loss.index,loss.profit,color=red),padding=5)
d.set_xlim(-950,0)
for ax,title in zip(axes.flat,['Monthly sales','Monthly profit','Profit margin by payment method','Subcategories with an annual loss']):
    ax.set_title(title,loc='left',weight='bold',color=navy,pad=12)
    ax.grid(False)
    ax.grid(axis='y' if ax in [a,b] else 'x',alpha=.35)
    sns.despine(ax=ax,left=True,bottom=True)
fig.savefig(out/'overview.png',dpi=160)
