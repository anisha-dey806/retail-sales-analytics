"""Reproducible retail sales analytics: KPIs, trends, RFM and Power BI exports."""
from pathlib import Path
import json
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT=Path(__file__).resolve().parents[1]
DATA=ROOT/"retail_sales.csv"
if not DATA.exists(): DATA=ROOT/"data"/"retail_sales.csv"
REPORTS=ROOT/"reports"; FIG=REPORTS/"figures"; BI=ROOT/"powerbi"/"data"
for p in (REPORTS,FIG,BI): p.mkdir(parents=True,exist_ok=True)
REQUIRED={"order_id","order_date","customer_id","product_name","category","region","sales_channel","quantity","sales","cost","profit"}

def bar(data,label,value,title,filename,horizontal=False):
    fig,ax=plt.subplots(figsize=(10,5.5))
    if horizontal:
        ax.barh(data[label].astype(str),data[value]); ax.invert_yaxis()
    else:
        ax.bar(data[label].astype(str),data[value]); ax.tick_params(axis="x",rotation=30)
    ax.set_title(title,fontsize=15,weight="bold",pad=14); ax.set_xlabel(value.replace("_"," ").title()); ax.grid(axis="x" if horizontal else "y",alpha=.2); ax.set_axisbelow(True)
    fig.tight_layout(); fig.savefig(FIG/filename,dpi=180,bbox_inches="tight"); plt.close(fig)

def main():
    if not DATA.exists(): raise FileNotFoundError("Place retail_sales.csv in the project root or data/ folder.")
    df=pd.read_csv(DATA); missing=REQUIRED-set(df.columns)
    if missing: raise ValueError(f"Missing required columns: {sorted(missing)}")
    df["order_date"]=pd.to_datetime(df.order_date,errors="coerce")
    for c in ["quantity","sales","cost","profit"]: df[c]=pd.to_numeric(df[c],errors="coerce")
    df=df.dropna(subset=["order_id","order_date","customer_id","sales","profit"]).copy()
    if (df.sales<0).any() or (df.quantity<0).any(): raise ValueError("Negative sales or quantity values found.")
    df["month"]=df.order_date.dt.to_period("M").astype(str)
    orders=df.groupby("order_id",as_index=False).agg(order_date=("order_date","min"),customer_id=("customer_id","first"),sales=("sales","sum"),cost=("cost","sum"),profit=("profit","sum"),quantity=("quantity","sum"),region=("region","first"),sales_channel=("sales_channel","first"))
    revenue=float(df.sales.sum()); profit=float(df.profit.sum()); n_orders=int(orders.order_id.nunique()); n_customers=int(orders.customer_id.nunique())
    repeat=int((orders.groupby("customer_id").order_id.nunique()>1).sum())
    k={"source_rows":len(df),"distinct_orders":n_orders,"distinct_customers":n_customers,"total_revenue":round(revenue,2),"total_cost":round(float(df.cost.sum()),2),"total_profit":round(profit,2),"profit_margin_pct":round(100*profit/revenue,2) if revenue else 0,"average_order_value":round(revenue/n_orders,2) if n_orders else 0,"repeat_customers":repeat,"repeat_customer_rate_pct":round(100*repeat/n_customers,2) if n_customers else 0,"units_sold":int(df.quantity.sum()),"average_items_per_order":round(float(orders.quantity.mean()),2),"date_start":str(df.order_date.min().date()),"date_end":str(df.order_date.max().date())}
    (REPORTS/"summary_metrics.json").write_text(json.dumps(k,indent=2),encoding="utf-8"); pd.DataFrame([k]).to_csv(REPORTS/"kpi_summary.csv",index=False)
    monthly=df.groupby("month",as_index=False).agg(revenue=("sales","sum"),profit=("profit","sum"),units=("quantity","sum"))
    monthly["orders"]=monthly.month.map(orders.assign(month=orders.order_date.dt.to_period("M").astype(str)).groupby("month").order_id.nunique()).fillna(0).astype(int); monthly.to_csv(REPORTS/"monthly_performance.csv",index=False)
    cat=df.groupby("category",as_index=False).agg(revenue=("sales","sum"),cost=("cost","sum"),profit=("profit","sum"),units=("quantity","sum")); cat["profit_margin_pct"]=(100*cat.profit/cat.revenue).round(2); cat=cat.sort_values("revenue",ascending=False); cat.to_csv(REPORTS/"category_performance.csv",index=False)
    reg=df.groupby("region",as_index=False).agg(revenue=("sales","sum"),profit=("profit","sum"),units=("quantity","sum")); reg["profit_margin_pct"]=(100*reg.profit/reg.revenue).round(2); reg=reg.sort_values("revenue",ascending=False); reg.to_csv(REPORTS/"regional_performance.csv",index=False)
    ch=df.groupby("sales_channel",as_index=False).agg(revenue=("sales","sum"),profit=("profit","sum"),orders=("order_id","nunique"),units=("quantity","sum")); ch["profit_margin_pct"]=(100*ch.profit/ch.revenue).round(2); ch=ch.sort_values("revenue",ascending=False); ch.to_csv(REPORTS/"channel_performance.csv",index=False)
    prod=df.groupby(["product_name","category"],as_index=False).agg(revenue=("sales","sum"),profit=("profit","sum"),units=("quantity","sum")); prod["profit_margin_pct"]=(100*prod.profit/prod.revenue).round(2); prod.sort_values("revenue",ascending=False).to_csv(REPORTS/"product_performance.csv",index=False); prod.sort_values("revenue",ascending=False).head(10).to_csv(REPORTS/"top_10_products.csv",index=False)
    snap=orders.order_date.max().normalize()+pd.Timedelta(days=1)
    r=orders.groupby("customer_id").agg(last_purchase=("order_date","max"),frequency=("order_id","nunique"),monetary=("sales","sum")).reset_index(); r["recency_days"]=(snap-r.last_purchase).dt.days
    r["R_score"]=pd.qcut(r.recency_days.rank(method="first"),5,labels=[5,4,3,2,1]).astype(int); r["F_score"]=pd.qcut(r.frequency.rank(method="first"),5,labels=[1,2,3,4,5]).astype(int); r["M_score"]=pd.qcut(r.monetary.rank(method="first"),5,labels=[1,2,3,4,5]).astype(int)
    r["RFM_score"]=r[["R_score","F_score","M_score"]].astype(str).agg("".join,axis=1)
    r["segment"]=np.select([(r.R_score>=4)&(r.F_score>=4)&(r.M_score>=4),r.F_score>=4,r.R_score<=2,(r.R_score>=3)&(r.F_score>=2)],["Champions","Loyal customers","At risk","Potential loyalists"],default="Others")
    r.to_csv(REPORTS/"rfm_customer_segments.csv",index=False); r.groupby("segment",as_index=False).agg(customers=("customer_id","count"),avg_monetary=("monetary","mean"),avg_frequency=("frequency","mean")).to_csv(REPORTS/"rfm_segment_summary.csv",index=False)
    cb=orders[["customer_id","order_date"]].copy(); cb["order_month"]=cb.order_date.dt.to_period("M"); first=cb.groupby("customer_id").order_month.min().rename("cohort_month"); cb=cb.join(first,on="customer_id"); cb["cohort_index"]=(cb.order_month-cb.cohort_month).apply(lambda x:x.n+1)
    cohort=cb.groupby(["cohort_month","cohort_index"]).customer_id.nunique().reset_index(name="active_customers"); cohort["cohort_size"]=cohort.groupby("cohort_month").active_customers.transform("first"); cohort["retention_rate"]=cohort.active_customers/cohort.cohort_size; cohort["cohort_month"]=cohort.cohort_month.astype(str); cohort.to_csv(REPORTS/"cohort_retention.csv",index=False)
    orders.to_csv(BI/"fact_orders.csv",index=False); df[["order_id","product_name","category","sales_channel","quantity","sales","cost","profit"]].to_csv(BI/"fact_order_lines.csv",index=False); orders[["customer_id"]].drop_duplicates().to_csv(BI/"dim_customers.csv",index=False)
    dates=pd.DataFrame({"date":pd.date_range(df.order_date.min().normalize(),df.order_date.max().normalize(),freq="D")}); dates["year"]=dates.date.dt.year; dates["quarter"]=dates.date.dt.quarter; dates["month_number"]=dates.date.dt.month; dates["month_name"]=dates.date.dt.month_name(); dates["year_month"]=dates.date.dt.to_period("M").astype(str); dates.to_csv(BI/"dim_date.csv",index=False)
    fig,ax=plt.subplots(figsize=(11,5.5)); ax.plot(monthly.month,monthly.revenue,marker="o",label="Revenue"); ax.plot(monthly.month,monthly.profit,marker="o",label="Profit"); ax.set_title("Monthly Revenue and Profit",weight="bold"); ax.tick_params(axis="x",rotation=35); ax.grid(alpha=.2); ax.legend(); fig.tight_layout(); fig.savefig(FIG/"monthly_revenue_profit.png",dpi=180); plt.close(fig)
    bar(cat,"category","revenue","Revenue by Product Category","category_revenue.png",True); bar(reg,"region","revenue","Revenue by Region","regional_revenue.png"); bar(ch,"sales_channel","revenue","Revenue by Sales Channel","channel_revenue.png"); bar(prod.nlargest(10,"revenue"),"product_name","revenue","Top 10 Products by Revenue","top_products_revenue.png",True)
    seg=r.segment.value_counts().rename_axis("segment").reset_index(name="customers"); bar(seg,"segment","customers","Customer Segments (RFM)","rfm_segments.png",True)
    p=cohort.pivot(index="cohort_month",columns="cohort_index",values="retention_rate"); fig,ax=plt.subplots(figsize=(10,6)); im=ax.imshow(p.values,aspect="auto",vmin=0,vmax=1,cmap="Blues"); ax.set_title("Customer Cohort Retention",weight="bold"); ax.set_xlabel("Months Since First Purchase"); ax.set_ylabel("Cohort Month"); ax.set_xticks(range(len(p.columns)),p.columns); ax.set_yticks(range(len(p.index)),p.index); fig.colorbar(im,ax=ax,label="Retention rate"); fig.tight_layout(); fig.savefig(FIG/"cohort_retention_heatmap.png",dpi=180); plt.close(fig)
    print(json.dumps(k,indent=2)); print(f"Reports: {REPORTS}; Power BI exports: {BI}")
if __name__=="__main__": main()
