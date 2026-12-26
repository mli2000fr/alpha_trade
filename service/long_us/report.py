"""Rapport HTML autonome, sans données externes."""

from html import escape

import pandas as pd

from . import monitor

STYLE = """
*{box-sizing:border-box}body{margin:0 auto;padding:32px 4%;max-width:1280px;background:#f3f6f7;color:#163143;font:15px/1.5 system-ui}
h1,h2,p{margin:6px 0 12px}h1{font-size:clamp(24px,4vw,36px)}h2{font-size:21px}
header{margin-bottom:24px}section{margin:18px 0;padding:24px;background:white;border-radius:12px;border:1px solid #dae4e6}
small,summary{color:#486371}a{color:#00665f;font-weight:600}summary{cursor:pointer;padding:12px 0}
.tag{color:#00665f;letter-spacing:1.6px;font-size:12px;font-weight:720;text-transform:uppercase}
.metrics{display:flex;flex-wrap:wrap;gap:12px;margin:18px 0}.metrics div{background:#edf5f5;border-radius:8px;flex:1;min-width:132px;padding:12px}
strong{font-variant-numeric:tabular-nums;display:block;font-size:24px}
.scroll{overflow:auto}table{width:100%;font-size:14px;white-space:nowrap;border-collapse:collapse;font-variant-numeric:tabular-nums}
th,td{text-align:right;border-bottom:1px solid #e0e9eb;padding:10px 8px}th{font-size:12px;color:#516875}td:first-child,th:first-child{text-align:left}
tbody tr:hover{background:#f4f8fa}.warn{color:#904600;background:#fff3dc;padding:12px;border-radius:6px}
"""


def fmt(n, unit=""):
    return "—" if pd.isna(n) else f"{n:.2f}{unit}".replace(".", ",")


def table(headers, rows):
    head = "".join(f"<th>{h}</th>" for h in headers)
    body = "".join("<tr>" + "".join(f"<td>{v}</td>" for v in row) + "</tr>" for row in rows)
    return f"<div class=scroll><table><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table></div>"


def detail(root, mode, session):
    key = root / mode / session
    report, frame = monitor.read(key)
    prefix = f"{mode}/{session}/"
    cards = {
        "Titres liquides": report["liquid"],
        "IV sur 3 jours": report["eligible"],
        "Retenus": report["selected"],
        "Titres en hausse à 5 j": fmt(100 * report["breadth"], " %") if report["breadth"] is not None else "—",
        "Taux US 10 ans · Δ": fmt(report["rate_change_bp"], " pb"),
    }
    metrics = "".join(f"<div>{k}<strong>{v}</strong></div>" for k, v in cards.items())
    coverage = " · ".join(f"{d} ({n})" for d, n in report["coverage_iv"].items())
    notes = []
    if report["status"] == "ABSTENTION_COUVERTURE":
        notes.append(
            "Abstention. Moins de 50 titres disposent des trois séances consécutives d’IV et des contrôles requis."
        )
    if report["status"] == "ABSTENTION_SCORE":
        notes.append("Abstention. Aucun score n’atteint 60 sur 100.")
    if report["eligible"] and report["quality"] < report["eligible"]:
        notes.append(
            f"Qualité fondamentale exploitable pour {report['quality']} titres sur {report['eligible']}. Les données manquantes ont un poids neutre."
        )
    warnings = sum(report["warnings"].values())
    if warnings:
        notes.append(f"{warnings} lots terminés avec avertissements dans les sources consultées.")
    alert = "".join(f"<p class=warn>{n}</p>" for n in notes)
    rows = []
    if report["selected"]:
        for symbol, row in frame[frame.selected].iterrows():
            rows.append(
                [
                    escape(symbol),
                    f"<b>{fmt(row.score)}</b>",
                    fmt(row.quality),
                    fmt(row.rebound),
                    fmt(row.risk),
                    fmt(row.context),
                    fmt(100 * row.ret5, "%"),
                    fmt(100 * row.iv3, "%"),
                    str(row.price_day)[:10],
                    escape(str(row.sector)) if pd.notna(row.sector) else "—",
                ]
            )
    stocks = (
        table(
            [
                "Titre",
                "Score",
                "Qualité",
                "Rebond",
                "Risque¹",
                "Contexte",
                "Perf. 5 j",
                "IV 3 j",
                "Dernier cours",
                "Secteur",
            ],
            rows,
        )
        if rows
        else ""
    )
    return f"""<section id="{mode}-{session}"><div class=tag>{mode} · sortie simulée le {report["exit_day"]}</div>
    <h2>Séance du {session}</h2><div class=metrics>{metrics}</div>{alert}
    <p>Couverture de l’IV par séance parmi les titres liquides · {coverage}</p>
    {stocks}<p><small>¹ Un score élevé indique un risque estimé plus faible. Le tiret indique une valeur indisponible.</small></p>
    <a href="{prefix}selection.csv">Sélection CSV</a> · <a href="{prefix}scores.csv">Détail des scores</a> ·
    <a href="{prefix}manifest.json">Sources et couverture</a></section>"""


def audit_panel(root):
    if not (root / "audit.csv").exists():
        return ""
    archived = pd.read_csv(root / "audit.csv")
    valid = archived[archived.selected.gt(0)]
    if valid.empty:
        return ""
    rest = valid[~valid.session.str.startswith("2026-10")]
    rows = []
    for arm, label in [
        ("detector", "Quatre dimensions"),
        ("iv", "IV seule"),
        ("dip_iv", "IV + repli"),
        ("universe", "Univers commun"),
    ]:
        rows.append(
            [
                label,
                fmt(valid[arm + "_net"].mean(), "%"),
                fmt(rest[arm + "_net"].mean(), "%"),
                fmt(valid[arm + "_win"].mean(), "%"),
                int(valid[arm + "_missing"].sum()),
            ]
        )
    return f"""<section><div class=tag>Exploration historique · audit du 20 décembre 2026</div>
    <h2>Comparaison à dix séances</h2>
    <p>{len(valid)} dates avec sélection sur {len(archived)} entre le {archived.session.min()} et le {archived.session.max()}.
    Rendements nets moyens par date, après 0,20 % de frais simulés.</p>
    {table(["Classement", "Net", "Hors octobre", "Gagnants", "Sorties manquantes"], rows)}
    <p class=warn>Les fenêtres se chevauchent et ces données ont servi à choisir les critères.
    La qualité fondamentale est renseignée pour {int(valid.quality.sum())} observations sur {int(valid.eligible.sum())}.</p>
    <a href="audit.csv">Résultats historiques par séance</a></section>"""


def dashboard(root, summary):
    decision = "06 h 10 Paris" if root.name == monitor.MORNING_ROOT.name else "13 h UTC"
    html = f"""<!doctype html><html lang="fr"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
    <title>LONG US · Simulation</title><style>{STYLE}</style><header><div class=tag>Recherche US / Simulation indépendante</div>
    <h1>Détecteur LONG · 10 séances</h1>
    <p>Décision à {decision} · 20 titres au maximum · Seuil de 60/100 · Aucun ordre envoyé</p>
    <small>Qualité 15 % · Rebond 35 % · Maîtrise du risque 35 % · Contexte 15 %. Le score n’est pas une probabilité de gain.</small></header>"""
    if len(summary):
        ordered = summary.sort_values(["session", "mode"], ascending=[False, True])
        first = ordered.iloc[0]
        html += detail(root, first["mode"], first.session)
        html += audit_panel(root)
        for mode, label in [("prospectif", "Suivi prospectif"), ("rejeu", "Rejeux historiques")]:
            group = ordered[ordered["mode"] == mode]
            if group.empty:
                continue
            rows = []
            for item in group.to_dict("records"):
                d = item["session"]
                status = item["status"].replace("_", " ").lower()
                if "detector_n" in item and pd.notna(item["detector_n"]):
                    status = f'<a href="{mode}/{d}/outcomes.csv">{status}</a>'
                rows.append(
                    [
                        f'<a href="#{mode}-{d}">{d}</a>',
                        item["exit_day"],
                        item["selected"],
                        status,
                        *(fmt(item.get(k + "_net"), "%") for k in ("detector", "iv", "dip_iv", "universe")),
                    ]
                )
            html += f"<section><h2>{label}</h2>" + table(
                ["Entrée", "Sortie", "Retenus", "État", "Détecteur", "IV seule", "IV + repli", "Univers"], rows
            )
            html += """<p><small>Rendements moyens de l’ouverture à la dixième clôture, hors dividendes, après 0,20 % de frais simulés.
            Les résultats incomplets excluent les sorties non mesurables. Les paniers successifs se chevauchent.</small></p>
            <a href="suivi.csv">Exporter le suivi</a></section>"""
        for item in ordered.iloc[1:].to_dict("records"):
            html += detail(root, item["mode"], item["session"])
    else:
        html += "<p>Aucune séance archivée.</p>" + audit_panel(root)
    monitor.publish(root, "index.html", html + "</html>")
