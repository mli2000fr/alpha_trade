"""Paired virtual E98-B/E105-B accounts fed by the sealed five-pilot selection."""

from math import isfinite

import pandas as pd

from common.virtual_portfolios import E98, MIXED

from . import e74, e83, e96, pilot


def proposals(cold, voices, prices):
    plans = [{t["symbol"]: t["weight"] for t in cold["guides"][name]["proposals"]} for name in e83.NAMES]
    normal = e83.combine(plans, voices, [0] * 5)
    reduced = e83.combine(plans, voices, cold["levels"])
    sizes, status = e96.adjust(prices, cold["marks"], reduced, normal)
    targets = []
    for symbol, size in sizes.items():
        votes = sum(symbol in plan for plan in plans)
        # E96-C already applies 75% when the gap widens. Restore 100% or cut to 50%.
        factor = (1.0 if votes >= 4 else 0.75 if votes == 3 else 0.5) if status["alert"] else 1.0
        if status["alert"] and votes != 3:
            size = size / 0.75 * factor
        close = float(prices.close[-1, prices.cols[symbol]])
        if not isfinite(close) or close <= 0:
            raise ValueError(f"Clôture invalide pour {symbol}")
        targets.append({"symbol": symbol, "weight": size, "close": close, "votes": votes, "consensus": factor})
    return targets, status


def protect(book, index, i, prices, reviews):
    """After the fifth settlement, before the next open, including missed publication days."""
    for symbol, lot in book.held.items():
        if index - lot["index"] != 4:
            continue
        close = float(prices.close[i, prices.cols[symbol]])
        if not isfinite(close) or close <= 0:
            raise ValueError(f"Clôture E105-B invalide pour {symbol}")
        before = lot["stop"]
        if close > lot["price"]:
            lot["stop"] = max(before, round(float(lot["price"] * 0.975), 2))
        reviews.append(
            {
                "symbol": symbol,
                "entry": lot["entry"],
                "decision": str(prices.dates[i].date()),
                "close5": close,
                "buy": lot["price"],
                "previous": before,
                "level": lot["stop"],
            }
        )


def build_pair(engine, day, group, prior, sessions, dates, inputs):
    if (
        group["model"] != e83.CHECKSUM
        or inputs["batch"] != e74.ACTIVE
        or group["day"] != str(day)
        or (prior and (set(prior["books"]) != set(E98) or prior["pilot_index"] + len(sessions) != group["index"]))
    ):
        raise ValueError("Journal E98 ou pilotes E83 incompatibles")
    index = prior["index"] + len(sessions) if prior else 0
    cold = group["cold"]
    warmup = max(0, e83.WARM - group["index"])
    if (cold is None) != bool(warmup):
        raise ValueError("Préparation E98 incohérente")
    active = prior is not None and prior["books"]["E98-B"]["preparation"] == 0
    capital = inputs["capital"]
    voices = group["books"]["E83-D"]["voices"]
    books = {}
    if warmup:
        for mode in E98:
            books[mode] = {
                "state": pilot.snapshot(pilot.restore(simulation=MIXED, capital=capital)),
                "targets": [],
                "transactions": [],
                "settlements": [],
                "local_index": 0,
            }
    else:
        symbols = {"SPY", *(t["symbol"] for g in cold["guides"].values() for t in g["proposals"])}
        if active:
            for book in prior["books"].values():
                symbols.update(book["state"]["held"])
                symbols.update(t["symbol"] for t in book["targets"])
        names = sorted(symbols)
        with engine.connect() as conn:
            bars = pilot.daily_bars(conn, names, dates[0], day)
            daily = {
                key: bars.pivot(index="date", columns="symbol", values=key)
                .astype(float)
                .reindex(index=pd.DatetimeIndex(dates), columns=names)
                for key in ("open", "low", "high", "close")
            }
            prices = pilot.Prices(daily)
            targets, status = proposals(cold, voices, prices)
            if status != group["books"]["E96-C"]["dispersion"]:
                raise ValueError("Dispersion des pilotes E98 incompatible")
            for mode in E98:
                previous = prior["books"][mode] if active else None
                if previous:
                    previous = dict(previous, index=previous["local_index"])
                reviews = []

                def after(book, idx, i, log=reviews):
                    protect(book, idx, i, prices, log)

                book, _ = e83.portfolio(
                    conn,
                    previous,
                    sessions if active else [],
                    prices,
                    daily["high"].values,
                    capital,
                    targets,
                    after_settle=after if mode == "E105-B" else None,
                )
                book.update(
                    local_index=book["index"], dispersion=status, voices=voices, levels=cold["levels"], reviews=reviews
                )
                books[mode] = book
    for mode, book in books.items():
        book.update(inputs=dict(inputs, mode=mode), index=index, day=str(day), entry=group["entry"], preparation=warmup)
    return {"books": books, "index": index, "pilot_index": group["index"]}
