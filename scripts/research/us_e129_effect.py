"""Relecture après migration et comparaison des cibles, sans apprentissage."""
import pandas as pd

from common.daily_bar_sources import select_daily_bars
from modelFactory.oracle.build_labels import nyse_sessions
from modelFactory.oracle.security_continuity import load_security_discontinuities
from modelFactory.oracle_path import directional, labels
from modelFactory.oracle_path.split_checks import review_bars
from scripts.repair_e129_splits import OTHER, SPLITS
from scripts.research.us_e129_sources import WORK, KEY, symbols, END
from scripts.research.us_e129_audit import save


def main():
    cal = nyse_sessions("2020-01-01", END)
    reg = load_security_discontinuities()
    cfg = directional.Settings(horizon_sessions=10)
    names = symbols()
    current = select_daily_bars(pd.read_parquet(WORK / "audit", filters=[("date", ">=", cal[0])]))
    warnings = {}
    groups = []
    for i in range(0, len(names), 25):
        part = names[i:i+25]
        warnings.update(review_bars(current[current.symbol.isin(part)], cal, part))
    save(pd.DataFrame.from_dict(warnings, orient="index").rename_axis("symbol").reset_index(), "controle_entrainement")
    print("Titres signalés", len(warnings))
    adjusted = sorted(set(OTHER) | set(SPLITS))
    old = select_daily_bars(pd.read_parquet(WORK / "before", filters=[("symbol", "in", adjusted),
                                                                      ("date", ">=", cal[0])]))
    for s in adjusted:
        a, b = [df[df.symbol == s].sort_values("date").reset_index(drop=True) for df in (old, current)]
        pd.testing.assert_frame_equal(a[KEY], b[KEY])
        prev, after = [labels.symbol_paths(g, cal, start=cal[0], end=cal[-1],
                                          registry=reg, horizon=10)[0].set_index("date") for g in (a, b)]
        left, right = [directional.labels(g, cal, cfg, reg.get(s, ()), include_net=True).set_index("date")
                       for g in (a, b)]
        pd.testing.assert_index_equal(left.index, right.index)
        groups.append(dict(symbol=s, lignes=len(a), amplitudes=int((prev.path_amplitude - after.path_amplitude).abs().gt(1e-6).sum()),
                           retours=int((left.net - right.net).abs().gt(1e-6).sum()),
                           inversions=int((left.long.ne(right.long) & left.long.notna() & right.long.notna()).sum())))
    impact = pd.DataFrame(groups)
    print(impact.to_string(index=False), impact.sum(numeric_only=True))
    save(impact, "cibles")
    for date in ("2026-10-16", "2026-10-19", END):
        print(date, current[current.date.eq(date) & current.symbol.isin(names)].symbol.nunique())


if __name__ == "__main__":
    main()
