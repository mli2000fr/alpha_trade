"""Audit E79 start states, label maturity, selection, orders, gains and large winners."""

import json
from pathlib import Path

import numpy as np
import pandas as pd

from scripts.research.us_e79_chart import draw
from scripts.research.us_e79_replay import FILES, provenance
from scripts.research.us_e79_selection import ARMS, DOC, HORIZONS, KEY, OUT, e62, panel

ID = ["arm", "bp", "period", "offset"]
RUN = ["period", "offset", "bp"]


def audit_estimates(x):
    # Independent date and ticker filters against underlying outcome rows.
    p = pd.read_parquet(panel.OUT / "E49.parquet")
    dates = pd.DatetimeIndex(sorted(p.date.unique()))
    if (
        len(x) != 3560
        or x.duplicated(KEY).any()
        or not pd.to_datetime(x.long_auc_available_date).lt(x.trade_date).all()
    ):
        raise ValueError("Invalid slate")
    for day, frame in x.groupby("trade_date"):
        t = dates.get_loc(day)
        available = p[p.net.notna() & p.available.between(dates[max(0, t - 59)], day)]
        if len(available) and not available.t.le(t - 11).all():
            raise ValueError("Future labels")
        for r in frame.itertuples():
            peers = available[available.symbol.ne(r.symbol)]
            band = peers[peers.bin.eq(int(10 * r.raw))]
            probs = []
            for n in HORIZONS:
                b = band[band.available.ge(dates[max(0, t + 1 - n)])]
                if getattr(r, f"n{n}") != len(b):
                    raise ValueError("Incorrect history size")
                probs.append(np.clip(r.raw + (b.y - b.raw).sum() / (len(b) + 20), 0, 1))
            group = band[band.tier.eq(r.tier)] if r.tier >= 0 else band

            def payoff(sign, peers=peers, group=group):
                a = peers[peers.y == sign].net
                b = group[group.y == sign].net
                baseline = a.mean() if len(a) else (0.05 if sign else -0.05)
                return (b.sum() + 20 * baseline) / (len(b) + 20)

            win, loss = payoff(1), payoff(0)
            tail = (group.net.ge(0.2).sum() + 20 * (peers.net.ge(0.2).mean() if len(peers) else 0)) / (len(group) + 20)
            val = np.mean(probs) * win + (1 - np.mean(probs)) * loss
            np.testing.assert_allclose(
                [r.p5, r.p10, r.p20, r.p60, r.p_multi, r.win, r.loss, r.tail, r.expected],
                [*probs, np.mean(probs), win, loss, tail, val],
                rtol=0,
                atol=1e-10,
            )


def audit(accounts, daily, orders, plans, slate):
    if len(accounts) != 252 or accounts.duplicated(ID).any() or accounts.max_positions.max() > 5:
        raise ValueError("Incomplete simulation")
    if (
        daily.duplicated(ID + ["date"]).any()
        or not (daily.signal < daily.date).all()
        or not (plans.signal < plans.entry).all()
    ):
        raise ValueError("Chronology")
    if not orders.qty.gt(0).all() or not orders.qty.mod(1).eq(0).all():
        raise ValueError("Share quantities")
    if (
        slate.duplicated(["arm", *KEY]).any()
        or not slate.groupby(["trade_date", "arm"]).size().unstack().nunique(axis=1).eq(1).all()
    ):
        raise ValueError("Daily quota")
    allowed = pd.read_csv(DOC / "scores.csv")
    sel = allowed[allowed.allowed].set_index(["arm", *KEY], verify_integrity=True).index
    if not plans.rename(columns={"signal": "trade_date"}).set_index(["arm", *KEY]).index.isin(sel).all():
        raise ValueError("Not eligible")
    chosen = plans.rename(columns={"entry": "day"}).set_index([*ID, "day", "symbol"], verify_integrity=True).index
    bought = orders[orders.reason.eq("OPEN")].set_index([*ID, "day", "symbol"], verify_integrity=True).index
    if not bought.isin(chosen).all():
        raise ValueError("Purchase not proposed")
    fees = (orders.qty * orders.price * orders.bp / 10000).groupby([orders[k] for k in ID + ["day"]]).sum()
    index = daily.rename(columns={"date": "day"}).set_index(ID + ["day"])
    if not fees.index.isin(index.index).all():
        raise ValueError("Order outside replay")
    np.testing.assert_allclose(index.fees, fees.reindex(index.index, fill_value=0.0), rtol=0, atol=1e-6)
    d = {k: v.reset_index(drop=True) for k, v in daily.groupby(ID)}
    for r in accounts.itertuples():
        if r.period in ("reference", "ongoing"):
            rows = d[r.arm, r.bp, "continuous", 0].iloc[r.offset : r.offset + r.sessions]
        else:
            rows = d[r.arm, r.bp, r.period, r.offset]
        if len(rows) != r.sessions or not rows.date.is_monotonic_increasing:
            raise ValueError("Dates")
        np.testing.assert_allclose(rows.prior, [r.initial, *rows.nav.iloc[:-1]], rtol=0, atol=1e-6)
        np.testing.assert_allclose([rows.nav.iloc[-1], rows.fees.sum(), rows.buys.sum()], [r.end, r.fees, r.buys])
        if r.period == "fork":
            source = d["A", r.bp, "continuous", 0]
            np.testing.assert_allclose(r.initial, source.nav.iloc[113], atol=1e-6, rtol=0)
            if set(str(source.held.iloc[113]).split()) != set(str(rows.previous.iloc[0]).split()):
                raise ValueError("Inherited positions")
            if r.arm == "A":
                np.testing.assert_allclose(rows.nav, source.nav.iloc[114:], atol=1e-6, rtol=0)
        if r.period == "omit" and any(set(str(s).split()).intersection(r.excluded.split()) for s in rows.held):
            raise ValueError("Excluded name held")
    equity = pd.read_csv(e62.DOC / "equity.csv")
    for arm in ("A", "F"):
        ref = equity[equity.arm == arm]
        current = d[arm, 8, "continuous", 0]
        np.testing.assert_array_equal(current.date, ref.date)
        np.testing.assert_allclose(current.nav, ref.nav, rtol=0, atol=1e-6)


def evaluate(accounts):
    out = accounts.copy()
    for arm in ("A", "F"):
        ref = out[out.arm.eq(arm)].set_index(RUN, verify_integrity=True)[["end", "initial", "dd", "ret"]]
        out = out.join(ref.add_suffix("_" + arm), on=RUN, validate="m:1")
        out["gain_" + arm] = (out.end - out["end_" + arm]).where(
            np.isclose(out.initial, out["initial_" + arm], atol=1e-6, rtol=0)
        )
        out["dd_pts_" + arm] = 100 * (out.dd - out["dd_" + arm])
        out["ret_pts_" + arm] = 100 * (out.ret - out["ret_" + arm])
    rows = []
    for (arm, bp), z in out.groupby(["arm", "bp"]):
        main = z[z.period.isin(["continuous", "fresh", "fork"])]
        windows = z[z.period == "window"]
        if len(main) != 3 or len(windows) != 15:
            raise ValueError("Missing tests")
        wins = int(windows.gain_A.gt(1e-6).sum())
        omit = z[z.period == "omit"].gain_A.item()
        passed = main.gain_A.gt(1e-6).all() and main.dd_pts_A.ge(-1 - 1e-8).all() and wins >= 8 and omit > 1e-6
        rows.append(
            dict(
                arm=arm,
                bp=bp,
                wins_A=wins,
                median_A=windows.gain_A.median(),
                wins_F=int(windows.gain_F.gt(1e-6).sum()),
                omission=omit,
                worst_dd_pts=main.dd_pts_A.min(),
                beats_F=int(main.gain_F.gt(1e-6).sum()),
                passed=passed,
                **dict(zip(main.period, main.gain_A, strict=True)),
            )
        )
    result = pd.DataFrame(rows)
    result["both_fees"] = result.groupby("arm").passed.transform("all")
    return out, result


def winners(daily, orders, plans, slate):
    top = pd.read_csv(panel.DOC / "best_ten.csv")
    top = top[top.batch == "E49"].rename(columns={"date": "signal"})
    slates = slate.rename(columns={"trade_date": "signal"})
    slates = slates.merge(
        pd.read_csv(DOC / "scores.csv").rename(columns={"trade_date": "signal"})[
            ["arm", "signal", "symbol", "allowed"]
        ],
        on=["arm", "signal", "symbol"],
        validate="1:1",
    )
    rows = []
    for (arm, bp), z in daily[daily.period == "continuous"].groupby(["arm", "bp"]):

        def sample(x, arm=arm, bp=bp):
            return x[(x.arm == arm) & (x.bp == bp) & (x.period == "continuous")]

        tape = sample(orders)
        p = sample(plans)
        subset = slates[slates.arm == arm]
        j = top.merge(z[["signal", "date", "previous"]], on="signal", validate="m:1")
        j = j.merge(
            subset[["signal", "symbol", "allowed", "protected"]],
            how="left",
            on=["signal", "symbol"],
            validate="1:1",
            indicator=True,
        )
        j["selected"] = j.pop("_merge").eq("both")
        j["held"] = [r.symbol in str(r.previous).split() for r in j.itertuples()]
        j["proposed"] = pd.MultiIndex.from_frame(j[["signal", "symbol"]]).isin(p.set_index(["signal", "symbol"]).index)
        opened = tape[tape.reason == "OPEN"][["day", "symbol", "qty"]].rename(columns={"day": "date"})
        j = j.merge(opened, on=["date", "symbol"], how="left", validate="1:1")
        j["bought"] = j.qty.notna()
        closed = tape[tape.pnl.notna()].copy()
        top_lots = closed.rename(columns={"entry": "date"})[["date", "symbol", "pnl"]]
        j = j.merge(top_lots, on=["date", "symbol"], how="left", validate="1:1")
        rows.append(j.assign(arm=arm, bp=bp))
    detail = pd.concat(rows, ignore_index=True)
    if len(detail) != 120 or (detail.bought & detail.held).any():
        raise ValueError("Inconsistent winner count")
    detail.to_csv(DOC / "large_signals.csv", index=False)
    lots = orders[(orders.period == "continuous") & orders.pnl.notna()]
    base = lots[(lots.arm == "A") & (lots.pnl > 0)]
    summaries = []
    for (arm, bp), group in lots.groupby(["arm", "bp"]):
        j = detail[(detail.arm == arm) & (detail.bp == bp)]
        a = base[base.bp == bp]
        common = a.merge(group, on=["entry", "symbol"], suffixes=("_A", "_current"), validate="1:1")
        summaries.append(
            {
                "arm": arm,
                "bp": bp,
                "selected": j.selected.sum(),
                "held": j.held.sum(),
                "bought": j.bought.sum(),
                "pnl_exact": j.pnl.sum(),
                "positive_A": len(a),
                "same_entry": len(common),
                "same_profitable": common.pnl_current.gt(0).sum(),
                "closed": len(group),
                "positive": group.pnl.gt(0).sum(),
                "realised": group.pnl.sum(),
            }
        )
    pd.DataFrame(summaries).to_csv(DOC / "winners.csv", index=False)
    allocation = lots.groupby(["bp", "symbol", "arm"]).pnl.sum().unstack().fillna(0.0)
    allocation.to_csv(DOC / "contributions.csv")
    flows = slates.copy()
    selected_d = flows[flows.arm == "D"].set_index(["signal", "symbol"]).index
    flows["unique_E"] = flows.arm.eq("E") & ~flows.set_index(["signal", "symbol"]).index.isin(selected_d)
    dates = daily[(daily.period == "continuous") & (daily.bp == 8)][["arm", "signal", "date"]]
    flows = flows.merge(dates, on=["arm", "signal"], validate="m:1")
    buys = orders[(orders.period == "continuous") & (orders.bp == 8) & (orders.reason == "OPEN")]
    flows["buy"] = flows.set_index(["arm", "date", "symbol"]).index.isin(buys.set_index(["arm", "day", "symbol"]).index)
    if flows.buy.sum() != len(buys):
        raise ValueError("Unmatched entries")
    flows["buy_new"] = flows.buy & flows.new
    flows["buy_unique_E"] = flows.buy & flows.unique_E
    flows.groupby("arm")[["new", "buy", "buy_new", "protected", "unique_E", "buy_unique_E"]].sum().to_csv(
        DOC / "turnover.csv"
    )
    flows[flows.unique_E].to_csv(DOC / "protected_changes.csv", index=False)


def main():
    if provenance() != json.loads((OUT / "replay.json").read_bytes()):
        raise ValueError("Changed inputs")
    data = {}
    for name in FILES:
        frame = pd.concat([pd.read_csv(OUT / f"{a}_{name}.csv") for a in ARMS], ignore_index=True)
        data[name] = frame
        frame.to_csv(DOC / f"{name}.csv", index=False)
    audit_estimates(pd.read_csv(DOC / "estimates.csv", parse_dates=["trade_date"]))
    slate = pd.read_csv(DOC / "selections.csv")
    audit(**data, slate=slate)
    comp, summary = evaluate(data["accounts"])
    comp.to_csv(DOC / "comparisons.csv", index=False)
    summary.to_csv(DOC / "summary.csv", index=False)
    winners(data["daily"], data["orders"], data["plans"], slate)
    draw(data["daily"], comp, DOC / "e79.png")
    files = [
        *map(Path, json.loads((OUT / "inputs.json").read_bytes())),
        *OUT.glob("*.json"),
        *OUT.glob("*.parquet"),
        *OUT.glob("*.csv"),
        *Path("scripts/research").glob("us_e79_*.py"),
        Path("tests/test_us_e79_esperance.py"),
        *DOC.glob("*.md"),
        *DOC.glob("*.png"),
        *DOC.glob("*.csv"),
    ]
    counts = {name: len(df) for name, df in data.items()}
    counts["simulations"] = len(data["daily"].groupby(ID))
    counts["eligible"] = summary.loc[summary.both_fees & summary.arm.isin(list("BCDE")), "arm"].unique().tolist()
    manifest = {"checks": counts, "sha256": {f.as_posix(): panel.old.digest(f) for f in files}}
    (DOC / "manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(counts)


if __name__ == "__main__":
    main()
