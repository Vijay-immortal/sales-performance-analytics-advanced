"""Advanced sales performance: DuckDB SQL KPIs + discount/margin analysis + forecast holdout.
Seeded synthetic Superstore-style order lines, clearly labelled."""
import json, numpy as np, pandas as pd, duckdb
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]; rng=np.random.default_rng(7)
N=120_000
regions=["West","East","Central","South"]; cats={"Furniture":["Chairs","Tables","Bookcases"],
 "Office Supplies":["Paper","Binders","Storage"],"Technology":["Phones","Copiers","Accessories"]}
cat_list=list(cats); base_price={"Furniture":420,"Office Supplies":55,"Technology":380}
margin0={"Furniture":.18,"Office Supplies":.28,"Technology":.24}
dates=pd.Timestamp("2022-01-01")+pd.to_timedelta(rng.integers(0,365*4,N),unit="D")
cat=rng.choice(cat_list,N,p=[.3,.45,.25]); region=rng.choice(regions,N,p=[.32,.3,.22,.16])
sub=[rng.choice(cats[c]) for c in cat]
discount=np.clip(rng.beta(2,6,N)*0.7,0,0.7); qty=rng.integers(1,11,N)
price=np.array([base_price[c] for c in cat])*np.exp(rng.normal(0,.45,N))
sales=price*qty*(1-discount)
margin=np.array([margin0[c] for c in cat])-0.55*discount+rng.normal(0,.05,N)
df=pd.DataFrame({"order_date":dates,"region":region,"category":cat,"sub_category":sub,
 "quantity":qty,"discount":discount.round(3),"sales":sales.round(2),
 "profit":(sales*margin).round(2),"ship_days":rng.integers(1,9,N)})
df.to_csv(ROOT/"data/order_lines_synthetic.csv",index=False)

con=duckdb.connect(); con.register("orders",df)
kpi=con.execute("""SELECT COUNT(*) lines, ROUND(SUM(sales),0) sales, ROUND(SUM(profit),0) profit,
 ROUND(100*SUM(profit)/SUM(sales),2) margin_pct, ROUND(AVG(discount),3) avg_discount FROM orders""").fetchdf()
by_region=con.execute("""SELECT region, ROUND(SUM(sales),0) sales, ROUND(SUM(profit),0) profit,
 ROUND(100*SUM(profit)/SUM(sales),2) margin_pct FROM orders GROUP BY 1 ORDER BY sales DESC""").fetchdf()
by_cat=con.execute("""SELECT category, sub_category, ROUND(SUM(sales),0) sales, ROUND(SUM(profit),0) profit,
 ROUND(100*SUM(profit)/SUM(sales),2) margin_pct, ROUND(AVG(discount),3) avg_discount
 FROM orders GROUP BY 1,2 ORDER BY profit DESC""").fetchdf()
monthly=con.execute("""SELECT DATE_TRUNC('month',order_date) AS month, ROUND(SUM(sales),0) sales,
 ROUND(SUM(profit),0) profit FROM orders GROUP BY 1 ORDER BY 1""").fetchdf()
disc=con.execute("""SELECT CASE WHEN discount=0 THEN '0%' WHEN discount<=.1 THEN '1-10%'
 WHEN discount<=.2 THEN '11-20%' WHEN discount<=.35 THEN '21-35%' ELSE '36%+' END band,
 COUNT(*) lines, ROUND(100*SUM(profit)/SUM(sales),2) margin_pct,
 ROUND(100*AVG(CASE WHEN profit<0 THEN 1 ELSE 0 END),1) loss_line_pct
 FROM orders GROUP BY 1 ORDER BY MIN(discount)""").fetchdf()
for name,t in [("kpi",kpi),("by_region",by_region),("by_category",by_cat),("monthly",monthly),("discount_bands",disc)]:
    t.to_csv(ROOT/f"outputs/{name}.csv",index=False)

# forecast: last 6 months holdout, trend+seasonal-naive blend vs naive
m=monthly.copy(); m["t"]=range(len(m))
train,test=m.iloc[:-6],m.iloc[-6:]
coef=np.polyfit(train.t,train.sales,1); trend=np.polyval(coef,test.t)
seasonal=m.sales.iloc[-18:-12].values
pred=0.5*trend+0.5*seasonal
mape=lambda a,p: float(np.mean(np.abs(a-p)/a)*100)
fc={"holdout_months":6,"model_mape_pct":round(mape(test.sales.values,pred),2),
    "seasonal_naive_mape_pct":round(mape(test.sales.values,seasonal),2)}

plt.figure(figsize=(9,4)); plt.plot(m.month,m.sales,color="#2563eb"); plt.title("Monthly sales (synthetic)")
plt.tight_layout(); plt.savefig(ROOT/"charts/monthly_sales.png",dpi=150); plt.close()
plt.figure(figsize=(7,4)); plt.bar(disc.band,disc.margin_pct,color="#dc2626")
plt.ylabel("margin %"); plt.title("Margin by discount band"); plt.tight_layout()
plt.savefig(ROOT/"charts/discount_margin.png",dpi=150); plt.close()

summary={"data":"SEEDED SYNTHETIC Superstore-style order lines","kpi":kpi.to_dict("records")[0],
 "by_region":by_region.to_dict("records"),"discount_bands":disc.to_dict("records"),"forecast":fc}
(ROOT/"outputs/summary.json").write_text(json.dumps(summary,indent=2,default=str))
print(json.dumps(summary,indent=2,default=str))
