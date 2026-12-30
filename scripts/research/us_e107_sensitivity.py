"""Post-hoc E107 checks on the full path, keeping all downstream decisions dynamic."""

import json
from functools import partial
from pathlib import Path
from unittest.mock import patch

import numpy as np
import pandas as pd
from threadpoolctl import threadpool_limits

from scripts.research import us_e107_replay as trial
from scripts.research.us_e107_replay import DOC, SelectiveBook, e, old, prior, read


class RebuyControl(SelectiveBook):
    def settle(self, day, i, prices, tape, n, dividends, targets):
        # Match E106-C's extra ban on buying a still tracked symbol, even in a normal slot.
        blocked = {s for _, s in self.pending}
        return super().settle(
            day, i, prices, tape, n, dividends, {s: w for s, w in targets.items() if s not in blocked}
        )


def trials(m, raw):
    requests = read("requests").query("offset==20")
    accounts = read("accounts").query("offset==20")
    wait = read("accounts", prior.DOC).query("offset==20 and arm=='C'").set_index("bp")
    replacements = read("replacements").query("offset==20 and arm=='A' and filled")
    paths = [e.e62.replay.reset(raw[a][20:198]) for a in e.SOLO]
    days = [e.merged(x) for x in zip(*paths, strict=True)]
    crossings = set()
    rows = []
    with e.e62.audit_settlement(m, crossings):
        for bp in e.engine.FEES:
            r = requests[requests.bp == bp].sort_values("rank")
            groups = dict(tuple(r.groupby("entry")))
            control = accounts[accounts.bp == bp].set_index("arm")
            support = {(t.entry, t.symbol): (t.votes, t.growing) for t in r.itertuples()}
            plans = []
            for d in days:
                g = groups.get(str(d.day))
                plans.append({} if g is None else dict(zip(g.symbol, g.A, strict=True)))
            top = replacements[replacements.bp == bp].nlargest(2, "pnl")
            omit = list(zip(top.date, top.symbol, strict=True))
            if len(omit) != 2 or top.pnl.min() <= 0:
                raise ValueError("Missing profitable positions")
            tests = [("control", []), ("skip_both", omit), ("no_replacement", []), ("no_rebuy", [])]
            tests.extend(("skip_one", [k]) for k in omit)
            for name, excluded in tests:
                data = {k: [] for k in e.engine.FILES}
                cls = RebuyControl if name == "no_rebuy" else SelectiveBook
                factory = partial(
                    cls, mode="A", prices=m.prices, log=[], meta={}, support=support, attempts=[], locks=[], ledger=[]
                )
                selected = [
                    {s: w for s, w in p.items() if (str(d.day), s) not in excluded}
                    for p, d in zip(plans, days, strict=True)
                ]
                rule = trial.allowed if not name.startswith("no_") else lambda *_: False
                with patch.object(e.engine, "Book", factory), patch.object(trial, "allowed", rule):
                    e.engine.simulate(days, selected, "A", bp, "launch", 20, data)
                result = data["accounts"][0]
                if name in ("control", "no_rebuy", "no_replacement"):
                    reference = (
                        wait.loc[bp] if name == "no_rebuy" else control.loc["D" if name == "no_replacement" else "A"]
                    )
                    # D made no early replacements on this launch. Check all balances.
                    daily = read("daily", prior.DOC if name == "no_rebuy" else DOC)
                    arm = "C" if name == "no_rebuy" else "D" if name == "no_replacement" else "A"
                    curve = daily[(daily.offset == 20) & (daily.bp == bp) & (daily.arm == arm)]
                    np.testing.assert_allclose([o["nav"] for o in data["daily"]], curve.nav, atol=1e-7, rtol=0)
                    np.testing.assert_allclose(
                        [result["end"], result["dd"]], [reference.end, reference.dd], atol=1e-7, rtol=0
                    )
                if {(o["day"], o["symbol"]) for o in data["orders"] if o["reason"] == "OPEN"}.intersection(excluded):
                    raise ValueError("Excluded purchase")
                rows.append(
                    {
                        "bp": bp,
                        "trial": name,
                        "omitted": " ".join(f"{d}/{s}" for d, s in excluded),
                        "end": result["end"],
                        "dd": result["dd"],
                        "vs_A": result["end"] - control.loc["A", "end"],
                        "vs_B": result["end"] - control.loc["B", "end"],
                        "vs_D": result["end"] - control.loc["D", "end"],
                    }
                )
    if crossings - {("2026-03-03", "ZD")}:
        raise ValueError(crossings)
    return pd.DataFrame(rows)


def main():
    report = json.loads((DOC / "review.json").read_bytes())
    for name, value in report["sha256"].items():
        if e.digest(Path(name)) != value:
            raise ValueError(name)
    with threadpool_limits(limits=1):
        m, raw = old.r.inputs()
        results = trials(m, raw)
    results.to_csv(DOC / "sensitivity.csv", index=False)
    for path in [DOC / "review.json", DOC / "sensitivity.csv", Path("scripts/research/us_e107_sensitivity.py")]:
        report["sha256"][path.as_posix()] = e.digest(path)
    (DOC / "sensitivity.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(results.round(3).to_string(index=False))


if __name__ == "__main__":
    main()
