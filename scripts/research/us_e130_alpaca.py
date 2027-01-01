"""E130 · Contrôles Alpaca en lecture seule. Pas d'ordre, pas d'écriture SQL."""
from datetime import datetime, UTC
import json
from pathlib import Path
import time

import pandas as pd

WORK = Path("artifacts/research/us_e130")
DOC = Path("doc/backtesting/us_e130_20270101")
SOURCE = Path("doc/backtesting/us_e129_20270101/univers.csv")


def write(path, data):
    path.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")


def get(session, url, params):
    from service.alpaca.clientAlpaca import _build_headers
    pages = []
    while True:
        response = session.get("https://data.alpaca.markets" + url,
                               params=params, headers=_build_headers("default"), timeout=45)
        if response.status_code != 200:
            return dict(http=response.status_code, message=response.text[:150])
        page = response.json()
        pages.append(page)
        if not page.get("next_page_token"):
            return dict(http=200, pages=pages)
        params["page_token"] = page["next_page_token"]


def capture():
    from common.verified_http import verified_session
    from service.alpaca.trading_client import AlpacaTradingClient, BrokerApiError
    WORK.mkdir(exist_ok=True, parents=True)
    data = pd.read_csv(SOURCE, sep=";", decimal=",")
    names = sorted(data.loc[data.retard.gt(0), "symbol"])
    with verified_session() as session:
        client = AlpacaTradingClient(broker_mode="paper", account_id="default", session=session)
        for status in ("active", "inactive"):
            path = WORK / (status + ".json")
            if not path.exists():
                assets = client._request("GET", "/v2/assets", params={"status":status, "asset_class":"us_equity"})
                assert len(assets) > 100 and all(row["status"] == status for row in assets)
                write(path, dict(observed=datetime.now(UTC).isoformat(), rows=assets))
        active = {r["symbol"]: r for r in json.loads((WORK / "active.json").read_bytes())["rows"]}
        for feed in ("sip", "otc"):
            part = names if feed == "sip" else [s for s in names if active.get(s, {}).get("exchange") == "OTC"]
            path = WORK / (feed + ".json")
            if path.exists():
                continue
            result = get(session, "/v2/stocks/bars", dict(symbols=",".join(part), timeframe="1Day",
                start="2026-10-19", end="2026-12-31T23:59:59Z", adjustment="split", feed=feed,
                asof="-", limit=10000, sort="asc"))
            write(path, result)
            print(feed, result["http"], result.get("message", ""))
        path = WORK / "events.json"
        if not path.exists():
            result = get(session, "/v1/corporate-actions", dict(symbols=",".join(names),
                start="2026-04-01", end="2026-12-31", limit=1000, sort="asc",
                types="cash_merger,stock_merger,stock_and_cash_merger,name_change,redemption,worthless_removal,spin_off"))
            write(path, result)
            print("actions", result["http"], result.get("message", ""))
        for s in names:
            if s in active:
                continue
            path = WORK / (s + ".json")
            if path.exists():
                continue
            try:
                payload = client.get_asset(s)
            except BrokerApiError as e:
                if e.status_code != 404:
                    raise
                payload = dict(status="not_found")
            write(path, payload)
            time.sleep(.36)


if __name__ == "__main__":
    capture()
