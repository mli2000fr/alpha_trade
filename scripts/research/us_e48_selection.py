"""Audit pre/post-pilot rankings against immutable receipts, without publishing any orders."""

from pathlib import Path

import pandas as pd

from scripts.research.us_e48_identite import DOC, LIVE, PAIR, B, digest, invalid, js


def rerank(scores):
    """Fixed Oracle scores and 179 slots. The new boundary often has no archived LONG score."""
    x = scores.sort_values(["date", "oracle_rank"]).copy()
    if x.duplicated(["date", "symbol"]).any() or not (x.groupby("date").cumcount() + 1).eq(x.oracle_rank).all():
        raise ValueError("Invalid Oracle ranking")
    if not (x.long_rank.le(10) & x.long_probability.gt(0.5) & x.long_auc.ge(0.5)).eq(x.selected).all():
        raise ValueError("Different selection")
    ranked = x[x.oracle_rank.le(179) & x.long_probability.notna()].sort_values(
        ["date", "long_probability", "oracle_rank"], ascending=[True, False, True]
    )
    if not (ranked.groupby("date").cumcount() + 1).eq(ranked.long_rank).all():
        raise ValueError("Different LONG ordering")
    keep = ~invalid(x.date, x.symbol)
    x["new_rank"] = keep.groupby(x.date).cumsum().where(keep)
    x["promoted"] = x.new_rank.le(179) & x.oracle_rank.gt(179)
    y = x[x.new_rank.le(179) & x.long_probability.notna()].sort_values(
        ["date", "long_probability", "new_rank"], ascending=[True, False, True]
    )
    x["new_long"] = y.groupby("date").cumcount() + 1
    x["new_selected"] = x.new_long.le(10) & x.long_probability.gt(0.5) & x.long_auc.ge(0.5)
    return x


def history():
    x = pd.read_parquet(
        B / "rankings.parquet",
        columns=["long_probability", "long_rank", "oracle_rank", "long_auc", "selected", "date", "symbol"],
    )
    x = rerank(x)
    a = x[x.symbol.isin(PAIR)].copy()
    a["pool"] = a.oracle_rank.le(179)
    a["outside"] = invalid(a.date, a.symbol)
    a["scored"] = a.long_probability.notna()
    a.to_csv(DOC / "pair_rankings.csv", index=False)
    touched = x[x.promoted | x.new_selected.ne(x.selected)]
    touched.to_csv(DOC / "rank_changes.csv", index=False)
    track = x[x.symbol.isin(["SATS", "ECHO", "NAVI", "BK", "BNY", "ONT", "MEG", "GLPG", "LKFT"])]
    track.groupby("symbol").agg(
        first=("date", "min"), last=("date", "max"), scored=("long_probability", "count"), selected=("selected", "sum")
    ).to_csv(DOC / "other_symbols.csv")
    both = a.groupby("date")[["pool", "scored", "selected"]].sum()
    print(
        "Both",
        both.eq(2).sum().to_dict(),
        "promoted",
        x.promoted.sum(),
        "lost",
        sum(x.selected & ~x.new_selected),
        "added",
        sum(x.new_selected & ~x.selected),
    )
    print("new names", touched[touched.new_selected][["date", "symbol"]].to_dict("records"))
    counts = a.groupby(["symbol", "outside"])[["pool", "scored", "selected"]].sum()
    print(counts)


def pipeline():
    checks = []
    selected = []
    aliases = pd.read_csv(DOC / "db_aliases.csv")
    if not aliases.n.eq(2).all():
        raise ValueError("Multi-symbol groups require full expansion")
    universe = set(js(LIVE / "protocol.json")["universe"])
    aliases["a_in_model"] = aliases.symbol_a.isin(universe)
    aliases["b_in_model"] = aliases.symbol_b.isin(universe)
    aliases[aliases.a_in_model | aliases.b_in_model].to_csv(DOC / "universe_aliases.csv", index=False)
    db = pd.read_csv(DOC / "db_assets.csv")
    latest = db.loc[db.date.eq("2026-12-24") & db.identity.ne("match")].copy()
    latest["action"] = "check_absence"
    latest.loc[latest.same_id_now.notna(), "action"] = "check_rename"
    latest.loc[latest.identity.eq("different"), "action"] = "check_new_id"
    latest.loc[latest.symbol.eq("SATS"), "action"] = "separate_issuers"
    latest.loc[latest.symbol.eq("NAVI"), "action"] = "document_reorganization"
    latest.sort_values(["action", "symbol"]).to_csv(DOC / "review.csv", index=False)
    for folder in sorted(Path("artifacts/q051_paper").glob("q051-*")):
        report = js(folder / "selection.json")
        day = report["trade_date"]
        if report["batch_id"] != LIVE.parent.name or day > "2026-12-24":
            continue
        for path, h in [
            (folder / "selection.json", js(folder / "seal.json")["report_sha256"]),
            (folder / "selection.parquet", report["selection_sha256"]),
            (folder / "coverage.json", report["coverage"]["receipt_sha256"]),
            (folder / "alpaca_assets.json", report["coverage"]["assets_sha256"]),
            (LIVE / "protocol.json", report["protocol_sha256"]),
            (LIVE / "directional/manifest.json", report["directional_manifest_sha256"]),
        ]:
            if digest(path) != h:
                raise ValueError(f"Bad receipt {path.name}")
        c = js(folder / "coverage.json")
        x = pd.read_parquet(folder / "selection.parquet")
        if (
            x.symbol.duplicated().any()
            or set(x[x.selected].symbol) != set(report["selected"])
            or set(c["model_universe"]) != universe
        ):
            raise ValueError("Selection inconsistency")
        ids = db[db.date.eq(day)].set_index("symbol", verify_integrity=True)
        if set(ids.index) != universe:
            raise ValueError("Coverage mismatch")
        captured = pd.Series({s: v["asset_id"] for s, v in c["model_assets"].items()}).dropna()
        risk = []
        for f in folder.glob("accounts/*/risk.json"):
            step = js(f)
            if digest(f) != js(f.parent / "risk.seal.json")["risk_sha256"] or step["selection_sha256"] != digest(
                folder / "selection.json"
            ):
                raise ValueError("Different risk selection")
            risk.append(step)
        scores = x.set_index("symbol")
        eligible = set(c["eligible"])
        pre = set(x[x.selected_before_pilot].symbol)
        post = set(x[x.selected].symbol)
        for symbol in sorted(
            set(PAIR) | {"SATS", "ECHO", "NAVI"} | pre | post | set(ids.index[ids.identity.eq("different")])
        ):
            row = scores.loc[symbol] if symbol in scores.index else {}
            selected.append(
                {
                    "date": day,
                    "symbol": symbol,
                    "eligible": symbol in eligible,
                    "oracle_rank": row.get("oracle_rank"),
                    "long_rank": row.get("long_rank"),
                    "long_probability": row.get("long_probability"),
                    "before": symbol in pre,
                    "after": symbol in post,
                    "identity": ids.identity.get(symbol, "outside"),
                    "risk_approved": sum(
                        d["symbol"] == symbol and d.get("approved_shares", 0) > 0
                        for step in risk
                        for d in step["decisions"]
                    ),
                }
            )
        checks.append(
            {
                "date": day,
                "universe": len(universe),
                "eligible": len(eligible),
                "scored": len(x),
                "before": len(pre),
                "after": len(post),
                "unknown_id": int(ids.identity.eq("different").sum()),
                "absent": int(ids.identity.eq("absent").sum()),
                "repeated_active_ids": int(captured.duplicated().sum()),
                "mismatch_before": len(pre & set(ids.index[ids.identity.eq("different")])),
                "mismatch_after": len(post & set(ids.index[ids.identity.eq("different")])),
                "risk_files": len(risk),
            }
        )
    values = pd.DataFrame(checks).sort_values("date")
    daily = pd.read_csv(DOC / "db_predictions.csv").rename(columns={"prediction_date": "date"})
    if values.set_index("date").scored.to_dict() != daily.set_index("date").scored.to_dict():
        raise ValueError("Different prediction counts")
    values.to_csv(DOC / "pipeline.csv", index=False)
    pd.DataFrame(selected).sort_values(["date", "symbol"]).to_csv(DOC / "pipeline_cases.csv", index=False)
    print(values.to_string(index=False))


if __name__ == "__main__":
    history()
    pipeline()
