"""Catalogue, installation et exécution des batchs planifiés."""
from __future__ import annotations

from datetime import UTC, datetime
from pathlib import Path
from typing import Any
from zoneinfo import ZoneInfo

import streamlit as st

from ihm.pages import run_page_if_standalone
from ihm.services.batch_management import (
    BatchSpec,
    RIGHTS_BLOCK_STATUSES,
    build_install_command,
    build_run_command,
    build_uninstall_command,
    format_command,
    format_data_coverage,
    format_schedule,
    install_all_batches,
    install_batch,
    latest_cn_dragon_research_run,
    list_active_batch_runs,
    load_batch_specs,
    load_market_batch_specs,
    supports_batch_execution,
    query_windows_task_states,
    read_batch_log_tail,
    read_cn_daily_quality_history,
    read_fr_inpi_mapping,
    read_fr_consensus_state,
    start_batch,
    us_pipeline_recovery_state,
    uninstall_all_batches,
    uninstall_batch,
)
from ihm.services.db import get_last_query_error, get_runtime_db_config, safe_query
from ihm.services.process_registry import load_pipeline_history, read_pipeline_logs


@st.cache_data(ttl=15, show_spinner=False)
def _task_states() -> tuple[dict[str, dict[str, Any]], str | None]:
    return query_windows_task_states()


@st.cache_data(ttl=15, show_spinner=False)
def _latest_collection_runs() -> tuple[dict[str, dict[str, Any]], str | None]:
    frame = safe_query(
        """
        SELECT r.batch_name, r.provider, r.status, r.started_at, r.finished_at,
               r.requested_count, r.received_count, r.persisted_count,
               r.empty_count, r.failed_count, r.warning_count, r.error_message
        FROM pit_collection_runs r
        INNER JOIN (
            SELECT batch_name, MAX(started_at) AS max_started_at
            FROM pit_collection_runs GROUP BY batch_name
        ) latest
         ON latest.batch_name = r.batch_name
         AND latest.max_started_at = r.started_at
        UNION ALL
        SELECT 'analyst_snapshot_collection' AS batch_name, a.provider, a.status,
               a.started_at, a.finished_at, a.requested_symbols AS requested_count,
               a.successful_symbols AS received_count,
               (COALESCE(a.estimates_rows_inserted, 0)
                + COALESCE(a.eps_trend_rows_inserted, 0)
                + COALESCE(a.eps_revision_rows_inserted, 0)
                + COALESCE(a.targets_rows_inserted, 0)
                + COALESCE(a.recommendations_rows_inserted, 0)) AS persisted_count,
               a.empty_symbols AS empty_count, a.failed_symbols AS failed_count,
               (COALESCE(a.schema_error_count, 0) + COALESCE(a.parse_error_count, 0)) AS warning_count,
               NULL AS error_message
        FROM analyst_snapshot_collection_run a
        WHERE a.started_at = (SELECT MAX(started_at) FROM analyst_snapshot_collection_run)
        UNION ALL
        SELECT 'earnings_calendar_sync' AS batch_name, 'finnhub' AS provider,
               CASE a.status
                 WHEN 'success' THEN 'SUCCESS'
                 WHEN 'partial' THEN 'COMPLETED_WITH_WARNINGS'
                 ELSE 'FAILED'
               END AS status,
               a.started_at, a.finished_at, a.symbols_requested AS requested_count,
               NULL AS received_count, a.rows_upserted AS persisted_count,
               NULL AS empty_count,
               CASE WHEN a.status = 'failed' THEN 1 ELSE 0 END AS failed_count,
               CASE WHEN a.status = 'partial' THEN 1 ELSE 0 END AS warning_count,
               a.error_message
        FROM cleaning_audit_earnings_runs a
        WHERE a.id = (SELECT MAX(id) FROM cleaning_audit_earnings_runs)
        """
    )
    error = get_last_query_error()
    if frame.empty:
        return {}, error
    rows: dict[str, dict[str, Any]] = {}
    for row in frame.to_dict(orient="records"):
        rows[str(row.get("batch_name"))] = row
    return rows, error


def _priority_badge(priority: str) -> str:
    icons = {"P0": "🔴", "P1": "🟠", "P2": "🟡", "P3": "🔵", "P4": "⚪"}
    return f"{icons.get(priority, '⚪')} {priority}"


def _task_badge(task: dict[str, Any] | None) -> str:
    if not task:
        return "⚪ Non installé"
    state = str(task.get("state") or "Inconnu")
    if state == "Running":
        return "🔵 En cours"
    if not task.get("enabled", True) or state == "Disabled":
        return "⏸️ Installé, désactivé"
    return f"🟢 Installé · {state}"


def _value(value: Any) -> str:
    if value is None or str(value) in {"", "NaT", "nan", "None"}:
        return "—"
    return str(value)


def _last_run_failed(row: dict[str, Any] | None) -> bool:
    if not row:
        return False
    return str(row.get("status") or "").strip().upper() in {
        "ERROR", "FAILED", "FAILURE", "KO",
    }


def _utc_timestamp(value: Any, *, naive_is_utc: bool) -> datetime | None:
    if value is None or str(value) in {"", "NaT", "nan", "None"}:
        return None
    try:
        parsed = value if isinstance(value, datetime) else datetime.fromisoformat(str(value))
        if parsed.tzinfo is None:
            if not naive_is_utc:
                return None
            parsed = parsed.replace(tzinfo=UTC)
        return parsed.astimezone(UTC)
    except (TypeError, ValueError):
        return None


def _database_time_label(value: Any) -> str:
    timestamp = _utc_timestamp(value, naive_is_utc=True)
    if timestamp is None:
        return _value(value)
    return timestamp.astimezone(ZoneInfo("Europe/Paris")).strftime("%Y-%m-%d %H:%M:%S Europe/Paris")


def _windows_last_run_failed(
    task: dict[str, Any] | None,
    row: dict[str, Any] | None = None,
) -> bool:
    if not task or not task.get("last_run_time"):
        return False
    if str(task.get("state") or "").strip().lower() == "running":
        return False
    try:
        failed = int(task.get("last_result")) != 0
    except (TypeError, ValueError):
        return False
    if not failed:
        return False
    windows_started = _utc_timestamp(task.get("last_run_time"), naive_is_utc=False)
    business_finished = _utc_timestamp(
        (row or {}).get("finished_at") or (row or {}).get("started_at"),
        naive_is_utc=True,
    )
    # A later successful manual/managed run supersedes an older Scheduler error.
    latest_status = str((row or {}).get("status") or "").strip().upper()
    return not (latest_status in {"SUCCESS", "COMPLETED", "OK", "COMPLETED_WITH_WARNINGS"}
                and windows_started and business_finished and business_finished >= windows_started)


def _batch_title(
    status_bits: list[str],
    name: str,
    row: dict[str, Any] | None,
    task: dict[str, Any] | None = None,
    *,
    catalog_status: str = "",
) -> str:
    title = f"{' · '.join(status_bits)} — {name}"
    # Rights/prudence is independent of an old successful or failed run.
    # Do not label missing-provider or technical blocks as legal restrictions.
    if catalog_status in RIGHTS_BLOCK_STATUSES:
        return f"**⛔ ⚖️ DROITS / PRUDENCE — {title}**"
    if catalog_status == 'DISABLED_REPLACED_BY_PIPELINE':
        # Intentional retirement, not an active incident. Historical failures
        # remain visible in the detail panel; never rewrite their run status.
        return title
    if _last_run_failed(row) or _windows_last_run_failed(task, row):
        return f":red[**{title}**]"
    return title


def _render_last_run(row: dict[str, Any] | None) -> None:
    if not row:
        st.caption("Aucune exécution suivie pour ce batch dans son périmètre.")
        return
    status = str(row.get("status") or "INCONNU")
    if status in {"SUCCESS", "COMPLETED", "OK"}:
        icon = "✅"
    elif status == "COMPLETED_WITH_WARNINGS":
        icon = "⚠️"
    else:
        icon = "🔄" if status == "RUNNING" else "❌"
    st.markdown(f"**Dernière collecte :** {icon} {status}")
    st.caption(
        f"Début {_database_time_label(row.get('started_at'))} · "
        f"Fin {_database_time_label(row.get('finished_at'))} · "
        f"demandés {_value(row.get('requested_count'))} · reçus {_value(row.get('received_count'))} · "
        f"persistés {_value(row.get('persisted_count'))} · échecs {_value(row.get('failed_count'))} · "
        f"alertes {_value(row.get('warning_count'))}"
    )
    if row.get("error_message"):
        st.error(str(row["error_message"]))


@st.dialog("Réinitialisation des comptes Alpaca PAPER", width="large")
def _paper_reset_preview() -> None:
    from service.paper_reset import operation
    from service.paper_reset.storage import Blocked
    st.warning("Cette action efface les données locales de default, test1 et test2. "
               "Aucun compte ne sera supprimé chez Alpaca. Aucun ordre ne sera envoyé ou annulé.")
    st.caption("Le guide reprend l’audit initial du 13 décembre 2026. Les compteurs ci-dessous sont actualisés à l’ouverture.")
    guide = Path(__file__).resolve().parents[2] / "doc" / "reinitialisation_comptes_alpaca_paper.md"
    try:
        content = guide.read_bytes()
        markdown = content.decode("utf-8")
    except (OSError, UnicodeError):
        st.error("Le guide de réinitialisation est indisponible sur ce poste.")
    else:
        st.download_button("📄 Télécharger le guide de réinitialisation (.md)", data=content,
                           file_name=guide.name, mime="text/markdown", on_click="ignore",
                           key="us_pipeline_reset_guide")
        with st.expander("Lire le guide dans cette fenêtre"):
            with st.container(height=420):
                st.markdown(markdown)
    try:
        with st.spinner("Lecture des compteurs de la base US…"):
            counts, default_virtual = operation.preview()
    except Blocked as exc:
        st.error(str(exc))
        return
    except Exception as exc:
        st.error(f"Contrôle préalable indisponible ({type(exc).__name__}). Aucun nettoyage.")
        return
    for metrics in (
        [("Ordres", "execution_broker_orders"), ("Exécutions", "execution_broker_fills"),
         ("Positions locales ouvertes", "open_positions")],
        [("Campagnes Winner", "execution_winner_campaigns"), ("Décisions", "risk_decisions"),
         ("Relevés de positions", "broker_positions_snapshots")],
    ):
        for col, (label, key) in zip(st.columns(3), metrics):
            col.metric(label, f"{counts[key]:,}".replace(",", " "))
    with st.expander("Détail des tables concernées"):
        st.dataframe([{"Table": name, "Lignes": n} for name,n in counts.items()
                      if name != "open_positions"], hide_index=True)
    st.write("Alpaca doit confirmer trois comptes PAPER distincts, sans position ni ordre ouvert sauf si l’option ci-dessous est cochée. "
             "Les watchers locaux s’arrêteront entre deux cycles. Les anciens comptes ayant déjà "
             "passé des ordres seront bloqués dans l’application jusqu’au remplacement de leurs clés.")
    st.caption("Sauvegarde SQL et fichiers en quarantaine dans backups/paper_reset. "
               "Les analyses GPT, les modèles, les backtests et les données de marché sont conservés.")
    st.caption("Les archives contiennent des données de compte non chiffrées. Protégez ce dossier. "
               "Si le nettoyage échoue après l’arrêt des watchers, vérifiez leur état dans l’étape 12.bis.")
    with st.form("paper_reset_confirm", clear_on_submit=True):
        st.checkbox("Sauvegarde obligatoire avant nettoyage", value=True, disabled=True)
        virtual = st.checkbox("Réinitialiser le pilote et tous les portefeuilles virtuels, y compris P1-A + P3-B, P2 brut + P4, sa variante mixte, les deux comptes E28, E33, E37, E42, E43, E53, E55, E56, les quatre comptes E74, les deux comptes E80, E83-A, E83-D, E87-B, E96-C, E98-B, E105-B, E113 et E114-A",
                              value=default_virtual)
        ignore_open = st.checkbox("Ignorer les positions et ordres ouverts chez Alpaca (je supprimerai moi-même les anciens comptes)", value=False)
        code = st.text_input("Code de confirmation", type="password", autocomplete="off")
        confirm = st.checkbox("Je confirme la réinitialisation des données locales des trois comptes PAPER.")
        left, right = st.columns(2)
        cancel = left.form_submit_button("Annuler")
        submit = right.form_submit_button("Réinitialiser définitivement", type="primary")
    if cancel:
        st.rerun()
    if not submit:
        return
    import inspect
    reset_params = inspect.signature(operation.reset).parameters
    if "ignore_open_positions_orders" not in reset_params and not any(
        param.kind == inspect.Parameter.VAR_KEYWORD for param in reset_params.values()
    ):
        st.error("La procédure chargée est une ancienne version. Redémarrez complètement l’application Streamlit, puis réessayez.")
        return
    bar = st.progress(0., text="Vérification de la confirmation")
    try:
        result = operation.reset(code, confirmed=confirm, reset_virtual=virtual,
                                 ignore_open_positions_orders=ignore_open,
                                 progress=lambda title,p: bar.progress(p,text=title))
    except Blocked as exc:
        bar.empty()
        st.error(str(exc))
    except ModuleNotFoundError as exc:
        import logging
        logging.getLogger(__name__).exception("Module absent pendant la réinitialisation PAPER")
        bar.empty()
        st.error(f"Opération interrompue : module Python absent : {exc.name or 'inconnu'}. "
                 "Vérifiez les verrous et le rapport avant reprise ; consultez le journal de l’application.")
    except Exception as exc:
        import logging
        logging.getLogger(__name__).exception("Erreur pendant la réinitialisation PAPER")
        bar.empty()
        st.error(f"Opération interrompue ({type(exc).__name__}). Vérifiez les verrous et le rapport avant reprise.")
    else:
        _latest_collection_runs.clear()
        _task_states.clear()
        st.session_state["paper_reset_receipt"] = result
        try:
            from ihm.pages.alpaca_accounts import _clear_page_caches
            _clear_page_caches()
        except Exception:
            st.cache_data.clear()
        st.rerun()


def _render_run_buttons(spec, *, disabled, recovery):
    """The dated recovery action is shown only for an unfinished pre-open session."""
    regular, catchup = st.columns(2) if recovery.get('visible') else (st.container(), None)
    with regular:
        if st.button('▶️ Lancer maintenant', key=f'batch_run_{spec.name}',
                     disabled=disabled, use_container_width=True):
            try:
                record = start_batch(spec, db_config=None if spec.name.startswith(('fr_','cn_')) else get_runtime_db_config())
            except Exception as exc:
                st.error(f'Impossible de lancer le batch : {exc}')
            else:
                st.success(f'Batch lancé en arrière-plan · run {record.run_id}')
                st.rerun()
    if catchup is not None:
        with catchup:
            day = recovery['trade_date']
            label = datetime.fromisoformat(day).strftime('%d/%m/%Y')
            if st.button(f'↩️ Rattraper le {label}', key=f'batch_recovery_{spec.name}',
                         disabled=disabled or not recovery.get('eligible'), use_container_width=True,
                         help='Traite la dernière séance clôturée. Les comptes déjà terminés sont conservés ; aucun déverrouillage automatique.'):
                try:
                    record = start_batch(spec, db_config=get_runtime_db_config(), recovery_date=day)
                except Exception as exc:
                    st.error(f'Rattrapage non lancé : {exc}')
                else:
                    st.success(f'Rattrapage de la séance {day} lancé · run {record.run_id}')
                    st.rerun()
        st.caption(f'Séance clôturée à rattraper : {day}. Le contrôle de clôture reste actif pour la séance courante.')
    if recovery.get('reason'):
        st.caption(recovery['reason'])


def _render_batch(
    spec: BatchSpec,
    task: dict[str, Any] | None,
    db_run: dict[str, Any] | None,
    *,
    run_as: str,
    active: list[dict[str, object]],
    recent: dict[str, object] | None,
) -> None:
    status_bits = [_priority_badge(spec.priority), _task_badge(task)]
    if not spec.enabled:
        status_bits.append(f"⏸️ Désactivé dans {Path(spec.catalog_path).name}")
    elif not spec.runnable:
        status_bits.append(f"🧪 {spec.status}")
    if active:
        status_bits.append("🔄 Lancé depuis cette IHM")

    with st.expander(_batch_title(status_bits, spec.name, db_run, task,
                                  catalog_status=spec.status), expanded=bool(active)):
        st.write(spec.description)
        if spec.status in RIGHTS_BLOCK_STATUSES:
            st.error("⛔ ⚖️ Blocage pour droits d'utilisation ou par prudence. "
                     "Ne pas relancer ni réactiver sans validation des autorisations. "
                     "Ce statut n'est pas une panne technique ni un constat d'illégalité ; "
                     "consulter les motifs et les conditions de déblocage ci-dessous.")
        if spec.supervision_dependencies:
            dependencies = ", ".join(
                f"`{name}`" for name in spec.supervision_dependencies
            )
            notice = spec.execution_notice or (
                "Exécuter les collecteurs supervisés avant ce contrôle qualité."
            )
            st.info(f"🔗 **Prérequis de supervision :** {dependencies}.\n\n{notice}")
        elif spec.execution_notice:
            st.info(spec.execution_notice)
        if spec.research_notice:
            st.warning(f"🔬 Usage recherche — {spec.research_notice}")
        if spec.name == 'fr_consensus_snapshot':
            st.info('Collecte prospective : historique à partir des vraies dates de réception. '
                    'Avant ML/backtest : qualifier identités, exercices et unités, puis joindre uniquement available_at <= heure de décision. '
                    'Les estimations reçues aujourd\'hui ne doivent jamais être injectées dans un backtest passé. '
                    'Collecter ne démontre pas un signal D1/D10 ; absent ne signifie pas zéro.')
            try:
                consensus = read_fr_consensus_state(spec)
                if consensus:
                    entries = consensus.get('symbols', {})
                    states = [v.get('status') for v in entries.values()]
                    st.caption(f"Observation {consensus.get('day')} : {states.count('COMPLETED')} snapshots archivés · "
                               f"{states.count('EXCLUDED_IDENTITY')} identités exclues · {states.count('NO_COVERAGE')} sans consensus · "
                               f"{states.count('FAILED')} échecs techniques. Disponibilité de recherche, pas validation ML.")
                    excluded = [{'Symbole': s, 'État': v.get('status'), 'Motif': v.get('reason')}
                                for s, v in entries.items() if v.get('status') in ('EXCLUDED_IDENTITY', 'NO_COVERAGE', 'FAILED')]
                    excluded += [{'Symbole': v.get('symbol'), 'État': 'EXCLUDED_REFERENCE', 'Motif': v.get('reason')}
                                 for v in consensus.get('reference_exclusions', [])]
                    if excluded:
                        with st.expander('Consensus FR : exclusions, absences et erreurs'):
                            st.dataframe(excluded, use_container_width=True, hide_index=True)
            except (ValueError, OSError) as exc:
                st.error(f'Checkpoint consensus indisponible : {type(exc).__name__}')
        if spec.name=='fr_fundamentals_sync':
            try:
                mapping=read_fr_inpi_mapping(spec)
                if mapping is None:
                    st.info('Correspondances INPI : recherche à lancer avant la collecte.')
                else:
                    counts=mapping.get('counts',{})
                    st.info(f"Correspondances : {counts.get('VERIFIED',0)} vérifiées · "
                            f"{counts.get('EXCLUDED',0)} exclues · {mapping.get('pending',0)} en attente "
                            f"/ {mapping.get('total_universe',0)} titres. Vérification actuelle, pas PIT historique.")
                    excluded=[{'Symbole':r.get('symbol'),'ISIN':r.get('isin'),'Motif':r.get('reason')}
                              for r in mapping.get('rows',[]) if r.get('status')=='EXCLUDED']
                    if excluded:
                        st.caption('Exclusions du mapping : aucun compte ne sera collecté pour ces correspondances.')
                        st.dataframe(excluded,use_container_width=True,hide_index=True)
                    if 'collection_completed_issuers' in mapping:
                        st.caption(f"Collecte : {mapping['collection_completed_issuers']} correspondances examinées. "
                                   'Comptes archivés en quarantaine uniquement ; reprise au prochain passage.')
                    if mapping.get('document_exclusions'):
                        with st.expander('Comptes exclus pendant la collecte — motifs'):
                            st.dataframe(mapping['document_exclusions'],use_container_width=True,hide_index=True)
            except (ValueError,OSError) as exc:
                st.error(f'Rapport de correspondances INPI indisponible : {type(exc).__name__}')
        if not spec.runnable:
            requirement = spec.activation_requirement or (
                f"Corriger le statut {spec.status} et passer enabled à true dans {Path(spec.catalog_path).name} "
                "uniquement après validation opérationnelle."
            )
            if spec.status=='DISABLED_REPLACED_BY_PIPELINE':
                st.info(f"⏸️ Désactivation volontaire — {requirement}")
            else:
                st.error(f"🔴 Activation bloquée — {requirement}")
            if spec.unlock_steps:
                st.markdown("**Comment le débloquer :**")
                for index, step in enumerate(spec.unlock_steps, start=1):
                    st.markdown(f"{index}. {step}")
        col1, col2 = st.columns(2)
        with col1:
            st.markdown(f"**Calendrier configuré :** {format_schedule(spec)}")
            st.markdown(f"**Couverture temporelle :** {format_data_coverage(spec)}")
            st.markdown(f"**Fournisseur(s) :** {spec.provider}")
            universe = spec.symbols_file or spec.universe_scope or "non applicable"
            st.markdown(f"**Univers :** {universe}")
        with col2:
            st.markdown(f"**Tâche Windows :** {spec.task_name}")
            scheduled_last = task.get("last_run_time") if task else None
            scheduled_text = _value(scheduled_last) if scheduled_last else "jamais via le planificateur"
            actual_last = (
                _database_time_label(db_run.get("started_at"))
                if db_run else _value(scheduled_last)
            )
            st.markdown(f"**Dernière exécution réelle connue :** {actual_last}")
            st.markdown(f"**Dernière exécution via le planificateur Windows :** {scheduled_text}")
            st.markdown(f"**Prochaine exécution Windows :** {_value(task.get('next_run_time') if task else None)}")
            if task and scheduled_last and task.get("last_result") is not None:
                st.markdown(f"**Code retour Windows :** {task['last_result']}")

        tables = ", ".join(spec.tables)
        st.markdown("**Tables impactées :** " + (tables or "aucune tant que la source n’est pas activée"))
        _render_last_run(db_run)

        if spec.name == "cn_daily_quality_17c":
            history = read_cn_daily_quality_history(spec)
            with st.expander("Qualité quotidienne CN — dernières séances"):
                st.caption(
                    "Rapports de contrôle en lecture seule. Les jours fermés sont exclus ; "
                    "la présence de rapports ne valide pas à elle seule le gate de sept séances consécutives."
                )
                if history:
                    st.dataframe([
                        {"Séance CN": row["session"], "Statut": row["status"],
                         "Gates OK": row["passed"], "Critiques": row["critical"],
                         "Alertes": row["warnings"], "Contrôles à examiner": row["alerts"]}
                        for row in history
                    ], hide_index=True, use_container_width=True)
                    st.caption(f"Dernier rapport : {history[0]['report_path']}")
                else:
                    st.info("Aucune séance CN ouverte contrôlée pour le moment.")

        with st.expander("Commandes et détails techniques"):
            if supports_batch_execution(spec):
                st.caption("Installation / réinstallation de la tâche Windows")
                st.code(format_command(build_install_command(spec, run_as=run_as)), language="powershell")
                st.caption("Exécution immédiate, sans attendre le calendrier")
                st.code(format_command(build_run_command(spec)), language="powershell")
            else:
                st.info("Launcher dédié non raccordé : aucune commande US de substitution.")
            st.caption("Désinstallation de la tâche Windows uniquement")
            st.code(format_command(build_uninstall_command(spec)), language="powershell")
            st.caption(f"Journal principal : {spec.log_file} · Statut de configuration : {spec.status}")

        recovery = us_pipeline_recovery_state(spec) if spec.name == 'us_pipeline' else {}
        install_col, run_col, uninstall_col = st.columns([1,2,1] if recovery.get('visible') else 3)
        with install_col:
            if st.button("♻️ Installer / réinstaller", key=f"batch_install_{spec.name}",
                         disabled=not supports_batch_execution(spec) or (Path(spec.catalog_path).name == "batch_fr.yaml" and not spec.runnable),
                         use_container_width=True):
                with st.spinner(f"Installation de {spec.name}…"):
                    result = install_batch(spec, run_as=run_as)
                if result.ok:
                    st.success("Tâche Windows installée ou mise à jour.")
                    _task_states.clear()
                else:
                    st.error(f"Échec de l’installation (code {result.returncode}).")
                    st.code((result.stderr or result.stdout or "Aucun détail")[-6000:], language="text")
        with run_col:
            scheduled_running = bool(task and str(task.get("state")) == "Running")
            disabled = not spec.runnable or bool(active) or scheduled_running
            _render_run_buttons(spec, disabled=disabled, recovery=recovery)
            if spec.name == "us_pipeline":
                if st.button("🗑️ Réinitialiser les comptes Alpaca PAPER", key="us_pipeline_reset_preview",
                             use_container_width=True):
                    _paper_reset_preview()
                receipt = st.session_state.get("paper_reset_receipt")
                if receipt:
                    st.success(f"Réinitialisation terminée · {sum(receipt['counts'].values()):,} lignes "
                               f"et {receipt['files']} éléments archivés.")
                    st.code(receipt["backup"], language=None)
                    if receipt["replace"]:
                        st.warning("Remplacez les clés de ces comptes avant la reprise puis rechargez "
                                   "les services et les watchers · " + ", ".join(receipt["replace"]))
                    with st.expander("Rapport de réinitialisation"):
                        st.json(receipt)
                    if st.button("Masquer le rapport", key="paper_reset_hide"):
                        st.session_state.pop("paper_reset_receipt", None)
                        st.rerun()
            if not spec.runnable:
                st.caption("Activation impossible tant que le batch est désactivé ou en attente de fournisseur/quota.")
            elif active:
                st.caption("Une exécution lancée depuis l’IHM est déjà active.")
            elif scheduled_running:
                st.caption("La tâche Windows est déjà en cours : un doublon est bloqué.")
        with uninstall_col:
            uninstall_disabled = task is None or bool(active) or scheduled_running
            if st.button(
                "🗑️ Désinstaller", key=f"batch_uninstall_{spec.name}",
                disabled=uninstall_disabled, use_container_width=True,
                help="Supprime uniquement la tâche du Planificateur Windows. Configuration, données et journaux sont conservés.",
            ):
                with st.spinner(f"Désinstallation de {spec.name}…"):
                    result = uninstall_batch(spec)
                if result.ok:
                    st.success("Tâche Windows désinstallée. Les données et la configuration sont conservées.")
                    _task_states.clear()
                    st.rerun()
                else:
                    st.error(f"Échec de la désinstallation (code {result.returncode}).")
                    st.code((result.stderr or result.stdout or "Aucun détail")[-6000:], language="text")
            if task is None:
                st.caption("Aucune tâche Windows à désinstaller.")

        launcher_log = read_batch_log_tail(spec)
        ihm_log = read_pipeline_logs(str(recent.get("run_id")), "all") if recent and recent.get("run_id") else ""
        if launcher_log or ihm_log:
            with st.expander("Derniers journaux"):
                selected_log = ihm_log or launcher_log
                st.code(selected_log[-12000:], language="text")
                st.download_button(
                    "Télécharger le journal affiché", selected_log,
                    file_name=f"{spec.name}.log", mime="text/plain",
                    key=f"batch_log_{spec.name}",
                )


def _render_bulk_result(action: str, results: dict[str, Any], skipped: list[str]) -> None:
    succeeded = [name for name, result in results.items() if result.ok]
    failed = {name: result for name, result in results.items() if not result.ok}
    if failed:
        st.error(
            f"{action} terminée avec erreurs : {len(succeeded)} succès, "
            f"{len(failed)} échec(s), {len(skipped)} ignoré(s)."
        )
        with st.expander("Détails des échecs globaux", expanded=True):
            for name, result in failed.items():
                st.markdown(f"**{name}** — code {result.returncode}")
                st.code((result.stderr or result.stdout or "Aucun détail")[-4000:], language="text")
    else:
        st.success(
            f"{action} terminée : {len(succeeded)} tâche(s) traitée(s), "
            f"{len(skipped)} ignorée(s). Actualisez les états pour confirmer."
        )
    if skipped:
        st.warning("Ignorés car en cours d’exécution : " + ", ".join(skipped))


def render() -> None:
    st.title("🗓️ Batchs planifiés")
    labels={'US_EQ':'États-Unis (US)','CN_A':'Chine (CN)','FR_EQ':'France (FR)'}
    if st.session_state.get('fr14_batch_market') == 'US_CN':
        st.session_state['fr14_batch_market']='US_EQ'
    market = st.selectbox("Périmètre des batchs", tuple(labels),
                          key="fr14_batch_market", format_func=labels.get)
    if market == "FR_EQ":
        from ihm.services.fr_batch_view import render_fr_batches
        render_fr_batches()
        return
    render_market_batches(market)


def render_market_batches(market: str) -> None:
    """Same controls/cards for US, CN and FR, with separate status sources."""
    captions={'US_EQ':'US · batch.yaml · alpha_trade',
              'CN_A':'CN · batch_cn.yaml et sections CN historiques · alpha_trade_cn',
              'FR_EQ':'FR · batch_fr.yaml · alpha_trade_fr · recherche fichiers uniquement'}
    st.caption(
        captions[market] + ' : rôle, priorité, état Windows, derniers runs et pilotage manuel. '
        'Les actions globales concernent uniquement ce marché.'
    )
    specs = load_market_batch_specs(market)
    tasks, task_error = _task_states()
    db_runs, db_error = _latest_collection_runs() if market=='US_EQ' else ({},None)
    if market=='FR_EQ':
        st.warning('Collecte recherche fichiers uniquement ; pas de publication SQL/canonique. Sources non qualifiées et sauvegardes restent bloquées. Aucune installation automatique.')
    names={s.name for s in specs}
    active = [r for r in list_active_batch_runs() if str(r.get('step_key','')).removeprefix('batch:') in names]
    active_by_batch: dict[str, list[dict[str, object]]] = {}
    for row in active:
        name = str(row.get("step_key") or "").removeprefix("batch:")
        active_by_batch.setdefault(name, []).append(row)
    history_by_batch: dict[str, dict[str, object]] = {}
    for row in load_pipeline_history():
        key = str(row.get("step_key") or "")
        if key.startswith("batch:"):
            history_by_batch.setdefault(key.removeprefix("batch:"), row)

    installed_runnable = sum(spec.task_name in tasks and spec.runnable for spec in specs)
    installed_dormant = sum(spec.task_name in tasks and not spec.runnable for spec in specs)
    top1, top2, top3, top4, top5 = st.columns(5)
    top1.metric("Configurés", len(specs))
    top2.metric("Exécutables (catalogues)", sum(spec.runnable for spec in specs))
    top3.metric("Installés et exécutables", installed_runnable)
    top4.metric("Installés mais dormants", installed_dormant)
    top5.metric("En cours via l’IHM", len(active))

    if installed_dormant:
        st.info(
            f"{installed_dormant} tâche(s) Windows sont installées mais neutralisées par "
            "enabled=false ou un statut d’attente dans leur catalogue. Elles ne collectent aucune donnée."
        )

    if task_error:
        st.warning(f"État du Planificateur Windows indisponible : {task_error}")
    if db_error:
        st.info(f"Historique détaillé indisponible : {db_error}")

    controls = st.columns([2, 2, 1, 1])
    search = controls[0].text_input(
        "Rechercher",
        placeholder="Nom, table, fournisseur…",
        help="Filtre les batchs sur leur nom, leur description, leurs tables et leur fournisseur.",
    )
    priorities = controls[1].multiselect(
        "Priorités", [f"P{i}" for i in range(5)], default=[f"P{i}" for i in range(5)]
    )
    state_filter = controls[2].selectbox(
        "État",
        ["Tous", "Installés", "Non installés", "Exécutables", "En attente"],
        help="Affiche tous les batchs ou uniquement ceux correspondant à l'état choisi.",
    )
    run_as = controls[3].selectbox(
        "Compte tâche", ["Interactive", "System"],
        help="Interactive est recommandé. System requiert généralement des droits administrateur.",
    )

    busy_names = {
        spec.name for spec in specs
        if active_by_batch.get(spec.name)
        or str((tasks.get(spec.task_name) or {}).get("state") or "") == "Running"
    }
    global_col1, global_col2, global_col3 = st.columns(3)
    if global_col1.button("🔄 Actualiser les états", use_container_width=True):
        _task_states.clear()
        _latest_collection_runs.clear()
        st.rerun()
    if global_col2.button(
        "♻️ Installer / réinstaller tous", use_container_width=True,
        help="Installe uniquement les tâches dont enabled=true dans leur catalogue. Les batchs désactivés ne sont pas touchés.",
    ):
        install_specs = [
            spec for spec in specs
            if spec.enabled and spec.name not in busy_names
        ]
        with st.spinner(f"Installation de {len(install_specs)} tâche(s) Windows…"):
            results = install_all_batches(install_specs, run_as=run_as)
        _task_states.clear()
        _render_bulk_result("Installation globale", results, sorted(busy_names))
    installed_specs = [spec for spec in specs if spec.task_name in tasks]
    uninstall_specs = [spec for spec in installed_specs if spec.name not in busy_names]
    if global_col3.button(
        "🗑️ Désinstaller tous les batchs",
        disabled=not installed_specs,
        use_container_width=True,
        help="Supprime toutes les tâches Batch installées, mais conserve les catalogues, les données et les journaux.",
    ):
        with st.spinner(f"Désinstallation de {len(uninstall_specs)} tâche(s) Windows…"):
            results = uninstall_all_batches(uninstall_specs)
        _task_states.clear()
        _render_bulk_result("Désinstallation globale", results, sorted(busy_names))

    needle = search.strip().lower()
    visible: list[BatchSpec] = []
    for spec in specs:
        installed = spec.task_name in tasks
        haystack = " ".join((spec.name, spec.description, spec.provider, " ".join(spec.tables))).lower()
        if spec.priority not in priorities or (needle and needle not in haystack):
            continue
        if state_filter == "Installés" and not installed:
            continue
        if state_filter == "Non installés" and installed:
            continue
        if state_filter == "Exécutables" and not spec.runnable:
            continue
        if state_filter == "En attente" and spec.runnable:
            continue
        visible.append(spec)

    st.caption(f"{len(visible)} batch(s) affiché(s) sur {len(specs)}.")
    for spec in visible:
        batch_active = active_by_batch.get(spec.name, [])
        recent = batch_active[0] if batch_active else history_by_batch.get(spec.name)
        if market=='FR_EQ':
            from service.fr.operational_batch_15a import latest_run
            last=latest_run(spec.name)
        elif market=='CN_A':
            last=latest_cn_dragon_research_run(spec)
        else:
            last=db_runs.get(spec.name)
        _render_batch(
            spec, tasks.get(spec.task_name), last,
            run_as=run_as, active=batch_active, recent=recent,
        )


run_page_if_standalone(__name__, render)
