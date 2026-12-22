"""Read-only, cached Alpaca SIP prices and corporate actions for E6 opportunities."""
from pathlib import Path
import json
from datetime import timedelta
import pandas as pd
import pandas_market_calendars as mcal

from scripts.research.us_e6_inference import OUT
from scripts.research.us_p5_inputs import pages

IV=Path("artifacts/research/us_e5_iv_spread/20261222-v1/candidates.parquet")
SCHEDULE=mcal.get_calendar("NYSE").schedule("2026-09-21","2026-12-17")


def requests():
    iv=pd.read_parquet(IV,columns=["date","symbol","dip_iv_rank"])
    selected=iv[iv.dip_iv_rank.le(20)][["date","symbol"]]
    if (OUT/"b29_pool.parquet").exists():
        b=pd.read_parquet(OUT/"b29_pool.parquet")
        b=b[b.selected][["date","symbol"]].copy()
        dates=mcal.get_calendar("NYSE").schedule("2026-09-18","2026-12-17").index
        b["date"]=b.date.map(dict(zip(dates[:-1],dates[1:])))
        selected=pd.concat([selected,b],ignore_index=True)
    by_day=selected.groupby("date").symbol.agg(set).to_dict()
    # Candidate on day j and every possible holding/expiry session through j+10.
    days=list(SCHEDULE.index)
    return {d:sorted(set.union({"SPY"},*(by_day.get(k,set()) for k in days[max(0,i-10):i+1])))
            for i,d in enumerate(days)}


def chunks(values,n=50):
    for i in range(0,len(values),n):
        yield values[i:i+n]


def fetch_daily(symbols):
    path=OUT/"daily_sip.parquet"
    have=OUT/"daily_requested.json"
    old=pd.read_parquet(path) if path.exists() else pd.DataFrame()
    asked=set(json.loads(have.read_text())) if have.exists() else set()
    rows=[]
    for group in chunks(sorted(set(symbols)-asked),100):
        for page in pages("/v2/stocks/bars",symbols=",".join(group),timeframe="1Day",feed="sip",adjustment="raw",
                          asof="-",sort="asc",limit=10000,start="2026-09-21T00:00:00Z",end="2026-12-18T00:00:00Z"):
            for symbol,bars in page["bars"].items():
                rows.extend(dict(symbol=symbol,**bar) for bar in bars)
        asked.update(group)
    if rows or not path.exists():
        pd.concat([old,pd.DataFrame(rows)],ignore_index=True).to_parquet(path,index=False)
        have.write_text(json.dumps(sorted(asked)))


def fetch_actions(symbols):
    path=OUT/"actions_sip.json"
    have=OUT/"actions_requested.json"
    old=json.loads(path.read_text()) if path.exists() else []
    asked=set(json.loads(have.read_text())) if have.exists() else set()
    for group in chunks(sorted(set(symbols)-asked),50):
        for page in pages("/v1/corporate-actions",symbols=",".join(group),start="2026-09-21",end="2026-12-17"):
            for kind,events in page["corporate_actions"].items():
                old.extend(dict(kind=kind,**event) for event in events)
        asked.update(group)
    path.write_text(json.dumps(old,indent=2))
    have.write_text(json.dumps(sorted(asked)))


def fetch_5m(required):
    folder=OUT/"intraday"
    folder.mkdir(exist_ok=True)
    for i,(day,symbols) in enumerate(required.items()):
        path=folder/f"{day.date()}.parquet"
        have=folder/f"{day.date()}.json"
        old=pd.read_parquet(path) if path.exists() else pd.DataFrame()
        asked=set(json.loads(have.read_text())) if have.exists() else set()
        rows=[]
        for group in chunks(sorted(set(symbols)-asked),100):
            row=SCHEDULE.loc[day]
            for page in pages("/v2/stocks/bars",symbols=",".join(group),timeframe="5Min",feed="sip",adjustment="raw",
                              asof="-",sort="asc",limit=10000,start=row.market_open.isoformat(),
                              end=(row.market_close-timedelta(seconds=1)).isoformat()):
                for symbol,bars in page["bars"].items():
                    rows.extend(dict(symbol=symbol,**bar) for bar in bars)
            asked.update(group)
        if rows or not path.exists():
            pd.concat([old,pd.DataFrame(rows)],ignore_index=True).to_parquet(path,index=False)
            have.write_text(json.dumps(sorted(asked)))
        if i%10==0 or rows and i==len(required)-1:
            print(str(day.date()),"symbols",len(asked),"new bars",len(rows),flush=True)


def main():
    required=requests()
    symbols=sorted(set.union(*(set(s) for s in required.values())))
    print("SIP symbols",len(symbols),"days",len(required),flush=True)
    fetch_daily(symbols)
    fetch_actions(symbols)
    fetch_5m(required)

if __name__=="__main__":
    main()
