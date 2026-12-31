"""Independent virtual journals, published only after sealing a B29 selection."""

import json
import logging
from datetime import UTC, date, datetime, timedelta

import pandas as pd

from common.p4_signal_decay import evaluate as decay
from common.virtual_portfolios import E74, E80, E83, E98, MIXED, journal, pair_directory, settings

from . import e28, e33, e37, e42, e113, e114, pilot, virtual_p2
from .pilot_journal import read_record

LOG = logging.getLogger(__name__)


def _guide(engine, root, folder, day, report, source, prices, day_grid, sessions, conn, prior, entry):
    """Fork P2 once, then settle E37's own pilot, historical sizing and exclusions."""
    frozen = read_record(folder.parent / "p2-signals-v1" / f"{day}.json")
    if frozen["sha256"] != source["inputs"]["source_sha256"]:
        raise ValueError("Source P2 incompatible")
    p2 = frozen["data"]
    if prior:
        book, i, history, _ = pilot.advance(conn, prior["guide"], sessions, prices, day_grid["high"].values)
    else:
        book = pilot.restore(p2["state"])
        i, history = p2["index"], p2["history"]
    history = [[d, v] for d, v in history if d >= str(prices.dates[-252].date())]
    frame = pd.read_parquet(folder / "selection.parquet").set_index("symbol", drop=False)
    candidates = json.loads(source["inputs"]["candidates"])
    symbols = [t["symbol"] for t in candidates]
    slate = frame.loc[symbols].copy().reset_index(drop=True)
    if any(
        t["oracle_rank"] != row.oracle_rank or abs(t["long_probability"] - row.long_probability) > 1e-12
        for t, row in zip(candidates, slate.itertuples(), strict=True)
    ):
        raise ValueError("Sélection LONG E37 incompatible")
    slate["rank"] = [t["rank"] for t in candidates]
    scores = p2["p2_scores"]
    if set(scores) != set(p2["expected_value"]) or not set(scores) <= set(symbols):
        raise ValueError("Classement P2 incompatible")
    scored = slate[slate.symbol.isin(scores)].copy()
    scored["ev"] = scored.symbol.map(p2["expected_value"])
    decisions = e37.evaluate(engine, root, scored, day, report)
    rarity = {s: v["percentile"] for s, v in decisions.items()}
    plan = pilot.forecast(book, i, prices, entry, scored, history, p2_scores=scores, rarity=rarity)
    virtual_p2.adjust(plan, scores)
    # P4 looks at the full B slate. Its history is independent of purchases.
    previous = prior["guide"]["p4_history"] if prior else {}
    if not prior and source["parent"]:
        files = sorted(journal(folder.parent, "P2-P4", source["inputs"]["capital"]).glob("????-??-??.json"))
        parent = read_record(max(f for f in files if f.stem < str(day)))
        if parent["sha256"] != source["parent"]:
            raise ValueError("Historique P4 incompatible")
        previous = parent["data"]["p4_history"]
    memory, checks = decay(slate, previous, source["index"], day, source["inputs"]["batch"])
    return (
        decisions,
        {
            "state": pilot.snapshot(book),
            "index": i,
            "entry": str(entry),
            "history": history,
            "p4_history": memory,
            "ranking": plan["ranking"],
            "targets": plan["targets"],
        },
        checks,
    )


def _targets(mode, proposed, book, decisions, checks):
    result = []
    for t in proposed:
        s = t["symbol"]
        if mode in ("E33", "E113", "E114-A", *e42.MODES):
            coefficient = decisions[s]["factor"]
            detail = {"factor": coefficient}
        else:
            coefficient = t["coeff"]["P2"] * checks[s]["p4_factor"]
            detail = {"coefficient": coefficient, **checks[s]}
        weight = t["weight"] * coefficient * book.mixed.factor
        if not 0 < weight <= 0.2 + 1e-10:
            raise ValueError("Poids virtuel invalide")
        result.append({"symbol": s, "weight": weight, "close": t["close"], **detail})
    return result


def publish(engine, folder, root, mode, *, now=None):
    cfg = settings()
    if mode not in cfg.followups or "P2-P4" not in cfg.enabled:
        raise ValueError("Profil virtuel inactif ou source P2-P4 désactivée")
    day, _, record, selection_hash = e28.selection(folder, cfg.capital)
    source = record["data"]
    inputs = {
        "mode": "E74" if mode in E74 else "E80" if mode in E80 else "E83" if mode in E83 else "E98" if mode in E98 else mode,
        "capital": cfg.capital,
        "batch": source["inputs"]["batch"],
        "source_sha256": record["sha256"],
        "selection_sha256": selection_hash,
    }
    if mode == "E114-A":
        sealed = e114.inputs_for(folder.parent, folder.name, day, source["entry"], inputs)
        inputs.update(e33_sha256=sealed["E33"]["sha256"], e113_sha256=sealed["E113"]["sha256"])
    if mode in E98:
        shared = read_record(journal(folder.parent, "E83-A", cfg.capital) / f"{day}.json")
        group = shared["data"]
        if group["inputs"] != dict(inputs, mode="E83") or group["entry"] != source["entry"]:
            raise ValueError("E98-B exige les cinq pilotes de la même sélection")
        inputs["e83_sha256"] = shared["sha256"]
    if mode == "E33":
        pair = read_record(folder.parent / pair_directory(cfg.capital) / f"{day}.json")
        if (
            pair["data"]["inputs"]["source_sha256"] != record["sha256"]
            or pair["data"]["inputs"]["capital"] != cfg.capital
        ):
            raise ValueError("E33 requiert la décision E26 du même pilote")
        inputs["pair_sha256"] = pair["sha256"]
    if mode == "E56":
        from . import e55, e56

        if "E55" not in cfg.followups or inputs["batch"] != e55.ACTIVE:
            raise ValueError("E56 attend les quatre pilotes E55 sur E49")
        shared = journal(folder.parent, "E55", cfg.capital)
        receipt = read_record(shared / f"{day}.json")
        votes = receipt["data"]
        if votes["inputs"] != dict(inputs, mode="E55") or votes["entry"] != source["entry"]:
            raise ValueError("E56 requiert les votes E55 de la même sélection")
        inputs["e55_sha256"] = receipt["sha256"]
    base = journal(folder.parent, mode, cfg.capital)
    base.mkdir(exist_ok=True)
    path = base / f"{day}.json"
    latest = max(base.glob("????-??-??.json"), default=None)
    previous = read_record(latest) if latest else None
    prior = previous["data"] if previous else None
    if latest == path:
        if prior["inputs"] != inputs:
            raise ValueError(f"{mode} déjà figé avec une autre sélection")
        return previous
    if prior and (latest > path or prior["inputs"]["capital"] != cfg.capital or prior["inputs"]["mode"] != inputs["mode"]):
        raise ValueError("Journal incompatible ou retour dans le temps")
    start = date.fromisoformat(prior["day"]) if prior else day
    cal = pilot.get_market_calendar("US_EQ", allow_us_weekday_fallback=False)
    grid = [
        s
        for s in cal.sessions(min(day - timedelta(days=415), start - timedelta(days=14)), day + timedelta(days=15))
        if s.is_open
    ]
    dates = [s.session_date for s in grid]
    i = dates.index(day)
    entry = grid[i + 1]
    sessions = grid[dates.index(start) + 1 : i + 1]

    def guard():
        stamp = now or datetime.now(UTC)
        if str(entry.session_date) != source["entry"] or not grid[i].close_at_utc < stamp < entry.open_at_utc:
            raise ValueError(f"{mode} exige la clôture du signal avant la prochaine ouverture")
        return stamp.isoformat()

    guard()
    if mode in E98:
        from .e98 import build_pair

        data = build_pair(engine, day, group, prior, sessions, dates[:i+1], inputs)
        data.update(version=1, day=str(day), entry=source["entry"], inputs=inputs, run_id=folder.name,
                    parent=previous["sha256"] if previous else None, frozen_at=guard())
        return pilot.publish(path, data)
    if mode in E74 or mode in E80 or mode in E83:
        if mode in E83:
            from .e83 import build
        elif mode in E80:
            from .e80 import build
        else:
            from .e74 import build

        data = build(engine, root, folder, day, source, prior, sessions, dates[:i+1], inputs)
        data.update(version=1, day=str(day), entry=source["entry"], inputs=inputs, run_id=folder.name,
                    parent=previous["sha256"] if previous else None, frozen_at=guard())
        return pilot.publish(path, data)
    if mode == "E53":
        from . import e53

        data = e53.build(engine, root, folder, day, source, prior, sessions, dates[:i+1], inputs)
        data.update(version=1, day=str(day), entry=source["entry"], inputs=inputs, run_id=folder.name,
                    parent=previous["sha256"] if previous else None, frozen_at=guard())
        return pilot.publish(path, data)
    names = [t["symbol"] for t in source["targets"]]
    symbols = {"SPY", *names}
    if mode == "E113":
        symbols.update(e113.candidates(source))
    if mode == "E56":
        symbols.update(votes["decisions"])
    if mode in ("E37", "E55"):
        symbols.update(t["symbol"] for t in json.loads(source["inputs"]["candidates"]))
        if mode == "E37" and not prior:
            symbols.update(read_record(folder.parent / "p2-signals-v1" / path.name)["data"]["state"]["held"])
    if prior:
        books = [prior]
        if mode == "E37":
            books.append(prior["guide"])
        if mode == "E55":
            books.extend(g for g in prior["guides"] if g)
        for last in books:
            symbols.update(last["state"]["held"])
            symbols.update(t["symbol"] for t in last["targets"])
    labels = sorted(symbols)
    extra = {}
    with engine.connect() as conn:
        bars = pilot.daily_bars(conn, labels, dates[0], day)
        daily = {
            k: bars.pivot(index="date", columns="symbol", values=k)
            .astype(float)
            .reindex(index=pd.DatetimeIndex(dates[: i + 1]), columns=labels)
            for k in ("open", "low", "high", "close")
        }
        prices = pilot.Prices(daily)
        book, index, _, trace = pilot.advance(
            conn, prior, sessions, prices, daily["high"].values, simulation=MIXED, capital=cfg.capital
        )
        if mode == "E55":
            from . import e55

            decisions, proposed, extra = e55.evaluate(
                folder, day, source, prior, index, conn, sessions, prices, daily["high"].values
            )
        elif mode == "E56":
            decisions, proposed, extra = e56.evaluate(shared, votes, dates[:i])
        elif mode == "E113":
            decisions, extra = e113.evaluate(source, prior, prices, dates[:i+1], index)
            proposed, checks = source["targets"], {}
        elif mode == "E114-A":
            proposed, checks = source["targets"], {}
            decisions, extra = e114.evaluate(sealed, proposed)
        elif mode in e42.MODES:
            decisions, extra = e42.evaluate(engine, root, folder, day, source, inputs, guard)
            proposed, checks = source["targets"], {}
        elif mode == "E33":
            decisions = e33.evaluate(day, names, prices, bars, pair["data"]["decisions"])
            proposed, checks = source["targets"], {}
        else:
            report = json.loads((folder / "selection.json").read_bytes())
            decisions, guide, checks = _guide(
                engine, root, folder, day, report, source, prices, daily, sessions, conn, prior, entry.session_date
            )
            proposed = guide["targets"]
            extra.update(guide=guide, ranking=guide["ranking"], reference_ranking=source["ranking"])
    if mode in ("E55", "E56"):
        targets = [dict(t, weight=t["weight"] * book.mixed.factor) for t in proposed]
    else:
        targets = _targets(mode, proposed, book, decisions, checks)
    row = {
        "version": 1,
        "day": str(day),
        "entry": source["entry"],
        "index": index,
        "inputs": inputs,
        "parent": previous["sha256"] if previous else None,
        "run_id": folder.name,
        "state": pilot.snapshot(book),
        "transactions": book.orders,
        "settlements": trace,
        "targets": targets,
        "decisions": decisions,
        "frozen_at": guard(),
        **extra,
    }
    return pilot.publish(path, row)


def observe(engine, folder, root):
    cfg = settings()
    common_day = None
    for mode in cfg.followups:
        if any(mode in group and mode != next(iter(group)) for group in (E74, E80, E83, E98)):
            continue
        try:
            row = publish(engine, folder, root, mode)["data"]
            if mode in E74 or mode in E80 or mode in E83 or mode in E98:
                LOG.info("%s · %d comptes virtuels publiés le %s · aucun ordre", row["inputs"]["mode"], len(row["books"]), row["day"])
            else:
                LOG.info("%s virtuel %s · %d propositions · aucun ordre", mode, row["day"], len(row["targets"]))
        except Exception:
            LOG.warning("%s virtuel indisponible. Les autres comptes continuent.", mode, exc_info=True)
            continue
        if mode in E98:
            common_day = row["day"]
    if common_day:
        try:
            from . import e110_panel

            if e110_panel.enabled(cfg):
                e110_panel.observe(folder.parent, root, common_day, cfg)
            else:
                LOG.warning("Validation E110 suspendue le %s. Les 32 portefeuilles doivent être actifs.", common_day)
        except Exception:
            LOG.warning("Validation E110 indisponible le %s. Les comptes restent indépendants.",
                        common_day, exc_info=True)


def initialize():
    """Initialize from the latest sealed pair only, never rerun the trading pipeline."""
    from .pipeline import ARTIFACTS
    from .virtual_reset import exclusive

    with exclusive(ARTIFACTS):
        _initialize()


def _initialize():
    from common.q051_paper import settings as policy
    from database.connection import get_sqlalchemy_engine
    from modelFactory.oracle_path.predict import model_root

    from .pipeline import ARTIFACTS, directory

    cfg = settings()
    latest = max((ARTIFACTS / pair_directory(cfg.capital)).glob("????-??-??.json"))
    pair = read_record(latest)["data"]
    folder = directory(pair["run_id"])
    config = policy()
    if pair["inputs"]["batch"] != config["model_batch_id"]:
        raise ValueError("Batch différent de la dernière paire")
    root = model_root(config["artifacts_dir"], config["model_batch_id"])
    engine = get_sqlalchemy_engine(db_name="alpha_trade")
    for mode in cfg.followups:
        row = publish(engine, folder, root, mode)["data"]
        if mode in E74 or mode in E80 or mode in E83 or mode in E98:
            row = row["books"][mode]
        print(mode, row["day"], row["entry"], row["state"]["nav"], len(row["targets"]), len(row.get("decisions", {})))


if __name__ == "__main__":
    initialize()
