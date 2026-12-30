"""T5.6 · Additive single-model transfer between two installed projects."""

from datetime import UTC, datetime

import streamlit as st

from ihm.services import migration_runner as jobs
from service.migration.profiles import MODEL_ONLY


def render_model_transfer(root, password, selected_model, export_tab, restore_tab, launch):
    with export_tab:
        st.info(
            "Le package chiffré contient les fichiers de prédiction du modèle et une ligne de "
            "alpha_trade.model_training_batch. Les historiques de marché, les prédictions, les comptes, "
            "les variables d’environnement et la configuration restent sur le PC source."
        )
        stamp = datetime.now(UTC).strftime("%Y%m%dT%H%M%SZ")
        output = st.text_input(
            "Nouveau répertoire du modèle chiffré",
            str(root / "backups" / "migrations" / f"modele-{stamp}"),
            key="t56_model_output",
        )
        confirm = st.text_input("Confirmer le mot de passe", type="password", key="t56_password_confirm")
        st.caption("Copier le répertoire complet sur le PC cible puis ouvrir T5.6 → Importer un modèle.")
        if st.button(
            "Exporter le modèle chiffré",
            key="t56_model_export",
            disabled=not output.strip() or not selected_model or len(password) < 12 or password != confirm,
        ):
            launch(
                {
                    "action": "export",
                    "root": str(root),
                    "output": output.strip(),
                    "password": password,
                    "backup_profile": MODEL_ONLY,
                    "selected_model": selected_model,
                }
            )
    with restore_tab:
        st.caption(
            f"Installation dans {root} avec la connexion alpha_trade de cette application. "
            "Les données de marché doivent déjà être disponibles sur ce PC."
        )
        folder = st.text_input("Répertoire du modèle contenant manifest.json", key="t56_model_folder").strip()
        activate = st.checkbox(
            "Activer ce modèle dans le profil US en cours après l’import", key="t56_model_activate", value=False
        )
        if activate:
            st.warning(
                "Cette option modifie le modèle du prochain us_pipeline, y compris les décisions PAPER. "
                "Elle peut suspendre E110 et les expériences liées à E49. Les backtests restent inchangés."
            )
        request = {"root": str(root), "folder": folder, "password": password, "activate": activate}
        if st.button(
            "Vérifier et prévisualiser le modèle", key="t56_preview_model", disabled=not folder or len(password) < 12
        ):
            launch(dict(action="plan_model", **request))
        saved = st.session_state.get("t56_model_plan")
        if not saved or saved[1:] != (folder, activate):
            return
        state = jobs.job_state(saved[0])
        plan = state.get("result")
        if not plan:
            progress = state.get("progress") or {}
            if progress.get("status") in ("FAILED", "CANCELED"):
                st.error(progress.get("message") or "Vérification interrompue.")
            else:
                st.info("Vérification en cours. Actualiser le résultat ou consulter Suivi et packages.")
                st.button("Actualiser le résultat", key="t56_refresh_model")
            return
        st.markdown(f"**{plan['batch']}** · {plan['file_count']} fichiers")
        st.write("Fichiers à installer." if plan["install"] else "Fichiers déjà identiques.")
        st.write("Une fiche à ajouter dans model_training_batch." if plan["insert"] else "Fiche SQL déjà identique.")
        st.caption(
            "Importer uniquement un package provenant d’un PC de confiance. Aucun ordre ne sera envoyé par l’import."
        )
        if st.button(
            "Importer ce modèle et l’activer" if activate else "Importer ce modèle",
            key="t56_import_model",
            disabled=len(password) < 12,
        ):
            launch(dict(action="import_model", approved_plan=plan["fingerprint"], **request))
