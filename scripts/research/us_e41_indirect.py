"""Explain execution differences after a skipped entry using the actual account trackers."""

import pandas as pd

from scripts.research.us_e41_tailles import DOC, OUT, RULES, engine, flags, load, scale


def main():
    _, _, (days, _, _, books), guides, z = load()
    nav = pd.read_csv(OUT / "equity.csv")
    records = []
    for bp, initial in books.items():
        state = {"B29": engine.fork(initial)}
        plans = {"B29": guides}
        for rule in RULES:
            state[rule] = engine.fork(initial)
            plans[rule] = scale(guides, flags(z, z[rule], len(days)), 0)
        for i, d in enumerate(days):
            for rule, b in state.items():
                targets = plans[rule][i]
                refused = {s for s in targets if b.loss.is_blacklisted(s, d.day, "buy")}
                buys = set(engine.advance(b, d, targets))
                if rule == "B29":
                    original = buys
                    blocked = refused
                    continue
                for s in sorted(original ^ buys):
                    reason = (
                        "direct"
                        if s not in targets
                        else ("loss_limit" if s in (refused if s in original else blocked) else "other")
                    )
                    records.append([rule, bp, d.signal, str(d.day), s, s in original, s in buys, reason])
                if abs(b.nav - nav.at[i + 1, f"{rule}_0_{bp}"]) > 1e-6:
                    raise ValueError("Different account path")
            if abs(state["B29"].nav - nav.at[i + 1, f"B29_{bp}"]) > 1e-6:
                raise ValueError("Different baseline")
    table = pd.DataFrame(records, columns=["rule", "bp", "signal", "entry", "symbol", "B29", "cash", "reason"])
    table.to_csv(DOC / "changes.csv", index=False)
    print(table.query("bp==8").groupby(["rule", "reason"]).size())


if __name__ == "__main__":
    main()
