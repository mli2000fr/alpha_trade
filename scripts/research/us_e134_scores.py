"""E134 — Paired score audit. Never select a runner-up using label availability."""
import numpy as np
import pandas as pd
from threadpoolctl import threadpool_limits

from scripts.research.us_e134_replay import (
    KEY, ROOTS, SOURCE, CONTEXT, ev, save, weights, archive,
)


def refit():
    rows, models, checks = [], {}, {}
    for label, root in ROOTS.items():
        published, record, manifest = weights(root)
        file = root/"expected_value/training-panel.parquet"
        assert ev.digest(file) == manifest["training_sha256"]
        fit, test = ev.split(pd.read_parquet(file), 2026)
        assert len(fit) == record["fit_rows"] and len(test) == record["check_rows"]
        assert fit.available.max() < test.date.min() <= test.available.max() < pd.Timestamp("2026-01-01")
        original = ev.score(published, test)
        rerun = ev.score(ev.fit_models(fit), test)
        np.testing.assert_allclose(original, rerun, atol=1e-10, rtol=0)
        np.testing.assert_allclose([original.ev.mean(), test.net.mean()],
                                   [record["mean_estimate"], record["mean_realized"]], atol=1e-12)
        for col in original:
            rows.append(dict(lot=label, score=col, apprentissage=len(fit), controle=len(test),
                             debut=test.date.min(), disponible=test.available.max(),
                             erreur_max=(original[col]-rerun[col]).abs().max()))
        models[label], checks[label] = published, test
    save(pd.DataFrame(rows), "verification")
    common = checks["candidat"].merge(checks["reference"][KEY], on=KEY, validate="1:1")
    return models, common


def ranks(frame, col):
    return frame.groupby("date")[col].rank()


def daily_corr(frame, col):
    # Spearman with average ranks, ignoring constant sessions.
    a, b = ranks(frame, col), ranks(frame, "net")
    a = a - a.groupby(frame.date).transform("mean")
    b = b - b.groupby(frame.date).transform("mean")
    def total(v):
        return v.groupby(frame.date).sum()
    return total(a*b) / np.sqrt(total(a*a)*total(b*b)).replace(0, np.nan)


def first(frame, col):
    return frame.sort_values(["date", col, "oracle_rank", "symbol"],
                             ascending=[True, False, True, True]).drop_duplicates("date").set_index("date")


def interval(corr, block=20, repetitions=5000):
    """Keep missing dates in calendar time when resampling daily rank correlations."""
    data = corr.to_numpy()
    rng = np.random.default_rng(134)
    starts = rng.integers(len(data), size=(repetitions, (len(data)+block-1)//block, 1))
    idx = ((starts+np.arange(block)) % len(data)).reshape(repetitions, -1)[:, :len(data)]
    return np.nanpercentile(np.nanmean(data[idx], axis=1), [2.5, 97.5])


def metrics(frame, context, stage, period):
    ok = frame.dropna(subset=["net"])
    picks = {k: first(frame, "ev_"+k) for k in ("A","N")}
    paired = picks["A"].net.notna() & picks["N"].net.notna()
    for k, pick in picks.items():
        score = ok["ev_"+k]
        rho = daily_corr(ok, "ev_"+k)
        lo, hi = interval(rho.reindex(pick.index))
        pos = ok.net.gt(0)
        yield dict(contexte=context, etape=stage, periode=period, estimation=k,
                   proposes=len(frame), mesures=len(ok), jours=frame.date.nunique(),
                   reel=ok.net.mean(), predit=score.mean(), biais=(score-ok.net).mean(),
                   erreur_absolue=(score-ok.net).abs().mean(),
                   rho=rho.mean(), jours_rho=rho.count(), rho_bas=lo, rho_haut=hi,
                   premiers_communs_mesurables=paired.sum(), premier=pick.net[paired].mean(),
                   changements_premier=picks["A"].symbol.ne(picks["N"].symbol).sum(),
                   frequence_gain=pos.mean(), probabilite=ok["prob_"+k].mean(),
                   gain_reel=ok.net[pos].mean(), gain_prevu=ok["gain_"+k][pos].mean(),
                   perte_reelle=-ok.net[~pos].mean(), perte_prevue=ok["loss_"+k][~pos].mean())


def main():
    models, common = refit()
    records, details, slates = [], [], []
    for context in ("controle", *CONTEXT):
        if context == "controle":
            panel = common
        else:
            name, before, _ = CONTEXT[context]
            panel = pd.read_parquet(SOURCE/name/"top.parquet").reset_index(drop=True)
            selected = archive(before)
            base = selected.loc[selected.signal.eq("base"), KEY]
            assert len(panel[panel.selected].merge(base, on=KEY, validate="1:1")) == len(base) == panel.selected.sum()
            assert panel.available.max() <= pd.Timestamp("2026-12-31")
        assert not panel.duplicated(KEY).any()
        assert ((panel.available > panel.date) | (panel.available.isna() & panel.net.isna())).all()
        scores = [ev.score(models[lot], panel).add_suffix("_"+k)
                  for k, (lot, _, _) in CONTEXT.items()]
        info = pd.concat([panel[KEY+["oracle_rank", "net", "available"]], *scores], axis=1)
        if context == "controle":
            records.extend(metrics(info, context, "Oracle", "2025"))
            continue
        base = info.loc[panel.selected].copy()
        controls = archive(CONTEXT[context][1])
        joined = base.merge(controls[controls.signal.eq("base")][KEY+["win"]], on=KEY, validate="1:1")
        # Native P2 Win and the native EV classifier share features and target.
        np.testing.assert_allclose(joined["prob_"+context], joined.win, atol=1e-12, rtol=0)
        print(context, "P2 Win contrôlé", len(joined), (joined["prob_"+context]-joined.win).abs().max())
        for stage, group in (("Oracle",info), ("LONG", base)):
            records.extend(metrics(group, context, stage, "2026"))
            for period, q in group.groupby(group.date.dt.to_period("Q")):
                records.extend(metrics(q, context, stage, str(period)))
        for k in CONTEXT:
            base["rang_"+k] = base.groupby("date")["ev_"+k].rank(ascending=False)
        details.append(base.assign(contexte=context))
        slates.append(base[KEY])
    save(pd.DataFrame(records), "qualite")
    save(pd.concat(details), "scores_long")
    print("Titres-dates LONG communs", len(slates[0].merge(slates[1], on=KEY)))
    print(pd.DataFrame(records).query('periode in ["2025","2026"]')[
        ["contexte","etape","estimation","mesures","reel","predit","rho","premier"]].round(5))


if __name__ == "__main__":
    with threadpool_limits(limits=1):
        main()
