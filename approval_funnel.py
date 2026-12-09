"""Private approval funnel report. Use official dashboard figures, never synthetic traffic.
CSV is a normalized local input, not an assumed Coupang export schema.
One row per Seoul calendar date; replace corrected days, do not append duplicates.
"""
import argparse,csv,datetime as dt,json,math
from pathlib import Path
from decimal import Decimal
TARGET=150000
BUFFER=200000
FIELDS=("date","views","affiliate_clicks","orders","eligible_sales_krw","commission_krw")
def number(row,key):
    raw=row.get(key,"").strip()
    if not raw:return None
    n=int(raw)
    if n<0:raise ValueError("Negative daily value; use corrected daily totals")
    return n
def report(rows):
    seen=set();data=[]
    for row in rows:
        day=dt.date.fromisoformat(row["date"])
        if day in seen:raise ValueError("Duplicate day")
        seen.add(day)
        data.append({k:number(row,k) for k in FIELDS[1:]})
    total={k:sum(r[k] for r in data) if data and all(r[k] is not None for r in data) else None for k in FIELDS[1:]}
    def ratio(a,b):
        return round(a/b,6) if a is not None and b is not None and b>0 else None
    s=total["eligible_sales_krw"];orders=total["orders"];clicks=total["affiliate_clicks"]
    # views and affiliate metrics are account aggregates, not attributable video conversions.
    return {"days":len(data),"totals":total,"official_sales_target_krw":TARGET,
        "internal_sales_target_krw":BUFFER,"remaining_krw":None if s is None else max(0,TARGET-s),
        "threshold_reached":None if s is None else s>=TARGET,
        "approval_status":"not inferred from sales",
        "orders_per_affiliate_click":ratio(orders,clicks),
        "average_eligible_sales_per_order_krw":ratio(s,orders),
        "affiliate_clicks_per_channel_view_proxy":ratio(clicks,total["views"]),
        "sales_per_1000_channel_views_proxy":ratio(s*1000 if s is not None else None,total["views"])}
def scenarios(remaining=TARGET):
    return [{"assumed_order_value_krw":a,"assumed_order_conversion":c,"needed_orders":math.ceil(remaining/a),
             "needed_affiliate_clicks":math.ceil(math.ceil(remaining/a)/c)}
            for a in (15000,25000,40000) for c in (.02,.05,.10)]
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--csv",type=Path);a=p.parse_args()
    if a.csv:
        if not a.csv.resolve().is_relative_to((Path.cwd()/"private_state").resolve()):p.error("Keep actual figures inside private_state/")
        with a.csv.open(encoding="utf-8-sig",newline="") as f:r=report(list(csv.DictReader(f)))
    else:r=report([])
    r["illustrative_scenarios"]=scenarios(r["remaining_krw"] if r["remaining_krw"] is not None else TARGET)
    print(json.dumps(r,ensure_ascii=False,indent=2))
