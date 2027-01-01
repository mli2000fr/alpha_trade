"""E130 · Décision à partir des actifs PAPER, des barres SIP et des opérations sur titres."""
from collections import defaultdict
import json
from pathlib import Path
import sys

import pandas as pd

from scripts.research.us_e130_alpaca import DOC, SOURCE, WORK

RULES = Path("config/data_quality/us_sip_exclusions.txt")
FILES = [Path("config") / folder / "univers_filtred_tradable.txt" for folder in ("univers", "univers_batch")]


def read(name):
    return json.loads((WORK / (name + ".json")).read_bytes())


def save(df, name):
    DOC.mkdir(parents=True, exist_ok=True)
    df.to_csv(DOC / f"{name}.csv", encoding="utf-8-sig", index=False, sep=";", decimal=",")


def decide():
    data = pd.read_csv(SOURCE, sep=";", decimal=",")
    assert len(data) == data.symbol.nunique() == 1786
    current = read("active")
    full = {row["symbol"]: row for row in current["rows"]}
    assert len(full) == len(current["rows"])
    sip, otc, events = read("sip"), read("otc"), read("events")
    assert sip["http"] == events["http"] == 200 and otc["http"] == 403 and "OTC" in otc["message"]
    changes = defaultdict(list)
    for page in events["pages"]:
        for category, rows in page["corporate_actions"].items():
            for e in rows:
                name = e.get("acquiree_symbol", e.get("old_symbol"))
                if name:
                    changes[name].append((category, e))
    history = defaultdict(list)
    for page in sip["pages"]:
        for key, bars in page["bars"].items():
            history[key].extend(bars)
    records = []
    summaries = [json.loads(p.read_bytes())["run_summary"] for p in sorted(
        Path("artifacts/ihm_pipeline_runs/import_alpaca_bar").glob("2026*/record.json"))]
    for row in data[data.retard.gt(0)].itertuples():
        s = row.symbol
        asset = full[s] if s in full else read(s)
        status = asset["status"]
        if status != "not_found":
            assert asset["symbol"] == s
        listed = status == "active" and asset.get("tradable") is True
        observations = history[s]
        last = max((x["t"][:10] for x in observations if x["v"] > 0), default="")
        if last and last > row.fin:
            raise ValueError(f"{s} cours postérieurs disponibles")
        if listed and asset["exchange"] != "OTC":
            raise ValueError(f"{s} actif coté, vérifier la collecte")
        if row.exchange_mic != "OTCM" and not changes[s]:
            raise ValueError(f"{s} opération à qualifier")
        case = ("95_OTC" if row.exchange_mic == "OTCM" and row.fin == "2026-10-16" else "65_autres")
        types, dates, successors = [], [], []
        for category, event in changes[s]:
            types.append(category)
            dates.append(event.get("effective_date", event["process_date"]))
            successors.append(event.get("new_symbol", event.get("acquirer_symbol", "")))
        next_code = ",".join(sorted(set(successors) - {""}))
        reason = "flux OTC non souscrit" if listed else (
            "non négociable" if status == "active" else "ancien code" if "name_changes" in types else "inactif après fusion")
        records.append(dict(symbol=s, groupe=case, marche=row.exchange_mic, dernier_cours=row.fin,
            statut_alpaca=status, negociable_paper=listed, motif=reason,
            operations=",".join(sorted(set(types))), date_operation=min(dates, default=""),
            autre_code=next_code, autre_deja_dans_univers=next_code in set(data.symbol) if next_code else None,
            autre_actif_negociable=full.get(next_code, {}).get("tradable", False) if next_code else None,
            dernier_sip_positif_depuis_19_octobre=last, lignes_sans_volume_apres_fin=sum(
                x["t"][:10] > row.fin and x["v"] == 0 for x in observations),
            imports_sans_barre=sum(s in (i or {}).get("failed_symbol_list", []) for i in summaries),
            observations_alpaca=",".join(e["id"] for _, e in changes[s]),
            nom_alpaca=asset.get("name"), id_actif=asset.get("id"), marche_alpaca=asset.get("exchange"),
            fractionnable=asset.get("fractionable"), achat_sur_marge=asset.get("marginable"),
            vente_a_decouvert=asset.get("shortable")))
    frame = pd.DataFrame(records).sort_values("symbol")
    assert len(frame) == 160
    remaining = set(data.symbol) - set(frame.symbol)
    assert len(remaining) == 1626 and all(full[s]["tradable"] and full[s]["exchange"] != "OTC" for s in remaining)
    save(frame[frame.groupe == "95_OTC"], "otc_95")
    save(frame[frame.groupe == "65_autres"], "autres_65")
    save(frame, "retraits")
    print(current["observed"], frame.groupby(["groupe", "motif"]).size())
    return data.symbol.tolist(), frame.symbol.tolist()


def install(initial, removals):
    # N'altérer ni les catalogues de collecte ni les univers archivés dans les modèles.
    frozen = set(initial)
    keep = frozen - set(removals)
    before = [path.read_text(encoding="utf-8-sig").strip().split(",") for path in FILES]
    if (len(frozen) != 1786 or len(keep) != 1626 or len(removals) != 160
            or before[0] != before[1] or set(before[0]) not in (frozen, keep)
            or len(before[0]) != len(set(before[0]))
            or (RULES.exists() and set(RULES.read_text(encoding="utf-8-sig").split()) != set(removals))):
        raise ValueError("Univers ou exclusions différents du périmètre E130, installation refusée")
    new = ",".join(s for s in before[0] if s in keep)
    for path in FILES:
        path.write_text(new + "\n", encoding="utf-8")
    RULES.write_text("\n".join(sorted(removals)) + "\n", encoding="utf-8")


if __name__ == "__main__":
    original, retired = decide()
    if "--install" in sys.argv:
        install(original, retired)
