"""Read-only supplement: B29-only symbols over the complete E6 evaluation range."""
import json
from pathlib import Path
import pandas as pd
from scripts.research.us_e6_prices import OUT, IV, chunks, pages, SCHEDULE


def main():
    x=pd.read_parquet(OUT/"b29_pool.parquet")
    b=set(x.loc[x.selected,"symbol"])
    iv=pd.read_parquet(IV,columns=["symbol","dip_iv_rank"])
    previous=set(iv.loc[iv.dip_iv_rank.le(20),"symbol"])|{"SPY"}
    names=sorted(b-previous)
    print("B29 supplement",len(names),flush=True)
    daily,events,intraday=[],[],[]
    for group in chunks(names,25):
        for page in pages("/v2/stocks/bars",symbols=",".join(group),timeframe="1Day",feed="sip",adjustment="raw",
                          asof="-",sort="asc",limit=10000,start="2026-09-21T00:00:00Z",end="2026-12-18T00:00:00Z"):
            for symbol,bars in page["bars"].items():
                daily.extend(dict(symbol=symbol,**bar) for bar in bars)
        for page in pages("/v1/corporate-actions",symbols=",".join(group),start="2026-09-21",end="2026-12-17"):
            for kind,actions in page["corporate_actions"].items():
                events.extend(dict(kind=kind,**event) for event in actions)
    from scripts.research.us_e6_prices import requests
    from datetime import timedelta
    required=requests()
    folder=OUT/"b29_intraday_cache"
    folder.mkdir(exist_ok=True)
    for j,(day,syms) in enumerate(required.items()):
        file=folder/f"{day.date()}.parquet"
        if file.exists():
            intraday.extend(pd.read_parquet(file).to_dict("records"))
            continue
        group=sorted(set(syms)&set(names))
        rows=[]
        if group:
            for page in pages("/v2/stocks/bars",symbols=",".join(group),timeframe="5Min",feed="sip",
                              adjustment="raw",asof="-",sort="asc",limit=10000,
                              start=SCHEDULE.at[day,"market_open"].isoformat(),
                              end=(SCHEDULE.at[day,"market_close"]-timedelta(seconds=1)).isoformat()):
                for symbol,bars in page["bars"].items():
                    rows.extend(dict(symbol=symbol,**bar) for bar in bars)
        if rows:
            pd.DataFrame(rows).to_parquet(file,index=False)
            intraday.extend(rows)
        if j%10==0:
            print(day.date(),"B29 intraday",len(intraday),flush=True)
    raw=pd.DataFrame(intraday)
    t=pd.to_datetime(raw.t,utc=True)
    raw["day"]=t.dt.tz_convert("America/New_York").dt.tz_localize(None).dt.normalize()
    raw=raw[t.ge(raw.day.map(SCHEDULE.market_open))&t.lt(raw.day.map(SCHEDULE.market_close))]
    assert not raw.duplicated(["symbol","t"]).any()
    raw.to_parquet(OUT/"b29_intraday_sip.parquet",index=False)
    pd.DataFrame(daily).to_parquet(OUT/"b29_daily_sip.parquet",index=False)
    (OUT/"b29_actions_sip.json").write_text(json.dumps(events,indent=2))
    (OUT/"b29_requested.json").write_text(json.dumps(names))
    print("B29 regular bars",len(raw),"daily",len(daily),"actions",len(events),flush=True)

if __name__=="__main__":
    main()
