"""T5.6 — complete, encrypted backup and portable restore."""
from datetime import datetime,timezone
import json
from pathlib import Path

import streamlit as st

from ihm.services import migration_runner as jobs
from service.migration.mysql import Connection,DATABASES
from dataclasses import asdict
from ihm.components.migration_command import render_restore_command
from service.migration.profiles import FULL,US_DAILY,MODEL_ONLY,list_models,news_context_days


def _launch(request,parent=None):
    try:
        path=jobs.start_job(request,job_parent=parent)
        st.session_state['t56_job']=path
        st.session_state['t56_follow']=path
        st.session_state['t56_jobs']=list(dict.fromkeys([path,*st.session_state.get('t56_jobs',[])]))[:20]
        if request['action']=='inventory':
            st.session_state['t56_inventory_job']=path
            st.session_state.pop('t56_inventory_result',None)
        elif request['action'] in ('export','restore','restore_files','restore_files_only','recover','import_model'):
            st.session_state['t56_clear_secrets']=True
        if request['action']=='plan_model':
            st.session_state['t56_model_plan']=(path,request['folder'],request['activate'])
        if request['action']=='import_model':
            st.session_state.pop('t56_model_plan',None)
        if request['action']=='plan':
            st.session_state['t56_plan_job']=path
        if request['action']=='plan_files_only':
            st.session_state['t56_files_job']=path
        st.rerun()
    except (ValueError,OSError) as exc:st.error(str(exc))


def _invalidate_restore_approval():
    st.session_state.pop('t56_plan_context',None)
    st.session_state['t56_replace']=False


def render_migration_panel():
    # Older versions used this widget key for the resulting plan as well.
    # Discard that stale value before Streamlit creates the button.
    if isinstance(st.session_state.get('t56_plan'),dict):
        st.session_state.pop('t56_plan',None)
    if st.session_state.pop('t56_clear_secrets',False):
        for name in ('t56_password','t56_password_confirm','t56_db_password'):st.session_state[name]=''
    root=jobs.PROJECT_ROOT
    recovered_plan=jobs.latest_completed_plan()
    if recovered_plan:
        _,saved,_=recovered_plan
        for key,field in (('t56_folder','folder'),('t56_target','target'),
                          ('t56_db_user','user'),('t56_dump','mysqldump'),('t56_mysql','mysql')):
            st.session_state.setdefault(key,saved.get(field) or '')
        st.session_state.setdefault('t56_rebuild',saved.get('rebuild_venv',True))
        st.session_state.setdefault('t56_skip_python_version_check',
                                    saved.get('skip_python_version_check',False))
        st.session_state.setdefault('t56_exclude_restore_databases',saved.get('exclude_databases',False))
    st.subheader('T5.6 — Sauvegarde complète et restauration sur un autre PC')
    st.caption('Sauvegarde complète, exploitation quotidienne US ou transfert d’un seul modèle. Tous les packages sont chiffrés.')
    st.info('La sauvegarde laisse le PC source fonctionner. La restauration attend uniquement la fin des batchs actifs du PC cible ; l’IHM peut rester ouverte. Rien ne redémarre automatiquement.')
    st.caption('Barres de progression et journal en direct dans l’onglet « Suivi et packages ».')
    password=st.text_input('Mot de passe des packages — sauvegarde ou restauration (12 caractères minimum)',
        type='password',key='t56_password',help='Pour restaurer, saisir le mot de passe utilisé lors de la création de cette sauvegarde. Il est différent du mot de passe MySQL cible.')
    labels={FULL:'Complète — US / FR / CN et toutes les archives',
            US_DAILY:'Exploitation quotidienne US — modèle choisi et données utiles',
            MODEL_ONLY:'Exporter / importer uniquement un modèle entraîné'}
    profile=st.selectbox('Contenu de la sauvegarde',list(labels),key='t56_backup_profile',format_func=labels.get)
    if profile==MODEL_ONLY:
        export_tab,restore_tab,follow_tab=st.tabs(['Exporter un modèle','Importer un modèle','Suivi et packages'])
    else:
        export_tab,restore_tab,follow_tab=st.tabs(['Créer une sauvegarde','Vérifier / restaurer','Suivi et packages'])
    with export_tab:
        selected_model=None
        if profile in (US_DAILY,MODEL_ONLY):
            models=list_models(root)
            by_id={m['batch_id']:m for m in models}
            identifiers=list(by_id)
            current=None
            try:
                import yaml
                conf=yaml.safe_load((root/'config.yaml').read_text(encoding='utf-8')) or {}
                for policy in (conf.get('us_pipeline') or {}).values():
                    if isinstance(policy,dict) and policy.get('enabled') and policy.get('model_batch_id') in by_id:
                        current=policy['model_batch_id'];break
            except (OSError,ValueError):pass
            selected_model=st.selectbox('Modèle à utiliser sur le PC cible',identifiers,
                index=identifiers.index(current) if current else 0 if identifiers else None,
                format_func=lambda b:f"{b} — H{by_id[b]['horizon']} — {len(by_id[b]['universe'])} titres"+
                    (f" — {by_id[b]['comment']}" if by_id[b]['comment'] else ''),key='t56_selected_model')
            if not identifiers:st.warning('Aucun modèle Oracle terminé disponible pour la sauvegarde allégée.')
        if profile==US_DAILY:
            st.info('Base US, modèle choisi, dépendance historique E53 pour le lot E49, cache SEC d’E28, code, configuration, variables et état des comptes. Les prédictions P2 du lot sont conservées sur 30 jours.')
            try:news_days=news_context_days(root)
            except (OSError,ValueError):news_days=100
            st.caption(f'Contexte conservé : 1 120 jours calendaires pour les cours/features ; {news_days} jours de news pour le recalcul avec contexte ; consensus et dépôts SEC limités selon la fraîcheur configurée (14 et 30 jours par défaut) ; 7 jours de bougies intraday et options. Les lignes parentes nécessaires sont ajoutées pour conserver les relations SQL. Ce package ne permet pas de reprendre un entraînement ni de longs backtests historiques.')
            st.caption('Le modèle choisi est raccordé uniquement dans la copie de config.yaml du package. Le PC source reste inchangé. Un modèle incompatible avec le parcours quotidien actif sera refusé avant export.')
    if profile==MODEL_ONLY:
        from ihm.components.migration_model import render_model_transfer
        render_model_transfer(root,password,selected_model,export_tab,restore_tab,_launch)
    else:
        _standard_transfer(root,password,profile,selected_model,export_tab,restore_tab)
    _follow(root,follow_tab,recovered_plan)


def _standard_transfer(root,password,profile,selected_model,export_tab,restore_tab):
    with export_tab:
        export_options=dict(backup_profile=profile,selected_model=selected_model) if profile==US_DAILY else {}
        exclude_export=st.checkbox('Exclure les bases de données de la sauvegarde',
            value=False,key='t56_exclude_export_databases',
            help='Aucun schéma, table ou donnée SQL ne sera exporté. Les fichiers SQL du projet restent inclus.')
        if exclude_export:
            export_options['exclude_databases']=True
            st.info('Les bases MySQL US, FR et CN et les fichiers SQLite connus ne seront pas sauvegardés ; transférez-les séparément. Les exports SQL déjà présents comme fichiers ne sont pas détectés.')
        base=root/'backups'/'migrations'
        stamp=datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ')
        output=st.text_input('Nouveau répertoire de sauvegarde',str(base/('alpha-trade-'+stamp)),key='t56_output')
        render_restore_command(output,pending=True)
        confirm=st.text_input('Confirmer le mot de passe',type='password',key='t56_password_confirm')
        dump=st.text_input('Client mysqldump.exe',r'D:\MySQL\MySQL Server 8.0\bin\mysqldump.exe',key='t56_dump')
        mysql=st.text_input('Client mysql.exe',r'D:\MySQL\MySQL Server 8.0\bin\mysql.exe',key='t56_mysql')
        st.caption('Sauvegarde à chaud : une transaction par base. Les bases et fichiers ne constituent pas un instantané global unique. Un fichier modifié pendant sa lecture peut faire échouer la sauvegarde, sans interrompre le travail du PC source.')
        if st.button('Inventorier les fichiers et les variables',key='t56_inventory'):
            _launch(dict(action='inventory',root=str(root),**{k:v for k,v in export_options.items() if k!='exclude_databases'}))
        inventory_job=st.session_state.get('t56_inventory_job')
        if inventory_job and (Path(inventory_job)/'progress.json').is_file():
            from ihm.components.migration_inventory import render_inventory_result
            render_inventory_result(inventory_job)
        result=st.session_state.get('t56_inventory_result')
        if result:
            st.dataframe(result['packages'],hide_index=True)
            with st.expander('Variables : noms, présence et origine (aucune valeur affichée)'):
                st.dataframe(result['variables'],hide_index=True)
        if st.button('Créer les packages chiffrés',key='t56_export',disabled=len(password)<12 or password!=confirm or profile==US_DAILY and not selected_model):
            _launch(dict(action='export',root=str(root),output=output,password=password,mysqldump=dump,mysql=mysql,**export_options))
    with restore_tab:
        folder=st.text_input('Répertoire contenant manifest.json',key='t56_folder')
        render_restore_command(folder)
        target=st.text_input('Projet sur le PC cible',r'D:\alpha_trade',key='t56_target')
        exclude_restore=st.checkbox('Restaurer sans toucher aux bases de données',
            value=False,key='t56_exclude_restore_databases',
            help='Ne sauvegarde, ne remplace et ne modifie aucune base cible ; les autres éléments sont restaurés.')
        if exclude_restore:
            st.warning('Les bases restent intactes, mais les fichiers de configuration et les variables d’environnement sauvegardés seront restaurés : vérifiez leurs paramètres de connexion avant toute reprise.')
        rebuild=st.checkbox('Recréer un nouvel environnement Python avec les versions sauvegardées',
            value=True,key='t56_rebuild',on_change=_invalidate_restore_approval,
            help='Décochez pour conserver le .venv existant sans le modifier. Vérifiez ensuite que ses dépendances conviennent au projet restauré.')
        st.caption('Si le projet cible a déjà un .venv à conserver, décochez cette case avant de prévisualiser. Ne renommez pas le .venv utilisé par l’IHM en cours.')
        skip_python_version_check=st.checkbox(
            'Ignorer le contrôle de version majeure.mineure de Python',
            value=False,key='t56_skip_python_version_check',
            help='À utiliser uniquement si vous acceptez le risque d’incompatibilité avec les dépendances ou le code restauré.')
        if skip_python_version_check:
            st.warning('Le contrôle Python est ignoré. La restauration peut réussir mais l’application ou ses dépendances peuvent ne pas fonctionner.')
        from ihm.components.migration_files_only import render_files_only_restore
        render_files_only_restore(folder,target,password,_launch)
        st.caption('Sur un PC vierge, copier le répertoire complet puis lancer restaurer.ps1. Python est requis ; MySQL ne l’est que pour restaurer les bases. Pour une sauvegarde sans bases, cocher l’option correspondante.')
        user=st.text_input('Utilisateur MySQL local cible (pour les bases du package)',value='root',key='t56_db_user')
        db_password=st.text_input('Mot de passe MySQL cible',type='password',key='t56_db_password')
        connections={n:asdict(Connection(user=user,password=db_password)) for n in DATABASES}
        # All input widgets must render before an action can rerun the page;
        # otherwise Streamlit cleans up a later widget's entered password.
        if st.button('Vérifier les packages sans restaurer',key='t56_verify',disabled=not folder or len(password)<12):
            _launch(dict(action='verify',folder=folder,password=password))
        context=dict(folder=folder,target=target,user=user,mysqldump=dump,mysql=mysql,
            rebuild_venv=rebuild,skip_python_version_check=skip_python_version_check)
        if exclude_restore:context['exclude_databases']=True
        missing=restore_preview_requirements(folder,target,password,user,db_password,exclude_databases=exclude_restore)
        if missing:
            st.info('Pour prévisualiser, renseigner : '+ ' ; '.join(missing)+'.')
        st.caption('La prévisualisation vérifie les packages et le PC cible sans restaurer ni remplacer de données.')
        if st.button('Prévisualiser la restauration',key='t56_plan'):
            if missing:
                st.error('Prévisualisation non lancée : '+ ' ; '.join(missing)+'.')
            else:
                st.session_state.pop('t56_plan_result',None)
                st.session_state.pop('t56_plan_job',None)
                st.session_state['t56_replace']=False
                st.session_state['t56_plan_context']=context
                _launch(dict(action='plan',folder=folder,target=target,password=password,connections=connections,
                    mysqldump=dump,mysql=mysql,rebuild_venv=rebuild,
                    skip_python_version_check=skip_python_version_check,**({'exclude_databases':True} if exclude_restore else {})))
        if not st.session_state.get('t56_plan_job'):
            recovered=jobs.completed_plan_for(context)
            if recovered:
                st.session_state['t56_plan_job'],st.session_state['t56_plan_result']=recovered
                st.session_state['t56_plan_context']=context
        job=st.session_state.get('t56_plan_job')
        state=jobs.job_state(job) if job else {}
        plan=state.get('result')
        if isinstance(plan,dict) and 'fingerprint' in plan:
            st.session_state['t56_plan_result']=plan
        plan=st.session_state.get('t56_plan_result')
        if plan and context==st.session_state.get('t56_plan_context'):
            st.json(plan)
            us_only=plan.get('target_database_names')==['alpha_trade']
            scope_label='la base US alpha_trade uniquement (FR/CN intactes)' if us_only else 'les trois bases US/FR/CN'
            python_action=('Un nouvel environnement Python sera créé.' if rebuild else
                'Le .venv existant reste intact ; aucune dépendance Python ne sera installée.')
            if exclude_restore:
                st.warning('La restauration remplace les fichiers gérés et les variables d’environnement, sans toucher aux bases. '+python_action)
                confirmation='Je confirme le projet cible et le remplacement des fichiers et variables sans les bases'
            else:
                st.warning('La restauration remplace '+scope_label+', puis installe les fichiers gérés. Après validation des bases, un échec des fichiers permet de reprendre uniquement leur installation. '+python_action)
                confirmation_scope='de '+scope_label if us_only else 'des trois bases US/FR/CN'
                confirmation='Je confirme le projet cible et le remplacement '+confirmation_scope
            ready=st.checkbox(confirmation,key='t56_replace')
            skip_existing_backup=st.checkbox('Sauter la sauvegarde de l’existant avant restauration',
                value=False,key='t56_skip_existing_backup')
            if skip_existing_backup:
                if exclude_restore:
                    st.error('Sans sauvegarde chiffrée de l’existant, la récupération après interruption ne sera pas disponible. Les bases restent intactes.')
                else:
                    st.error('Sans sauvegarde de l’existant, un échec pendant la restauration SQL ne pourra pas revenir automatiquement aux anciennes bases. Après validation SQL, une erreur de fichiers conservera les bases restaurées.')
            restore_missing=[]
            if not ready:restore_missing.append('cocher la confirmation de restauration')
            if len(password)<12:restore_missing.append('ressaisir le mot de passe des packages en haut de la page')
            if not db_password and not exclude_restore:restore_missing.append('ressaisir le mot de passe MySQL cible')
            if restore_missing:
                st.info('Pour activer « Restaurer », '+ ' ; '.join(restore_missing)+'.')
            if st.button('Restaurer après fermeture des services du PC cible',key='t56_restore',disabled=bool(restore_missing)):
                stamp=datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ')
                report=Path(folder).resolve()/'journaux'/('restauration-'+stamp)
                _launch(dict(action='restore',folder=folder,target=target,password=password,connections=connections,
                    mysqldump=dump,mysql=mysql,approved_plan=plan['fingerprint'],report_dir=str(report),
                    rebuild_venv=rebuild,skip_python_version_check=skip_python_version_check,
                    skip_existing_backup=skip_existing_backup,**({'exclude_databases':True} if exclude_restore else {})),
                    parent=Path(folder).resolve()/'journaux'/'jobs')
        elif plan:
            st.info('Les paramètres ont changé. Relancez la prévisualisation avant de restaurer.')
        pending=jobs.latest_files_pending(folder,target)
        if pending:
            pending_report,rebuild_on_resume=pending
            st.info('Les bases du package sont validées. L’installation des fichiers peut être relancée sans les réimporter.')
            st.caption('Rapport à reprendre : '+pending_report)
            st.caption('Reprise : création du nouvel environnement Python après les fichiers.' if rebuild_on_resume else
                'Reprise : aucune création ni modification du .venv.')
            if st.button('Reprendre uniquement les fichiers et modèles',key='t56_restore_files',
                         disabled=bool(missing)):
                _launch(dict(action='restore_files',folder=folder,target=target,password=password,
                    connections=connections,mysqldump=dump,mysql=mysql,report_dir=pending_report),
                    parent=Path(folder).resolve()/'journaux'/'jobs')
        st.caption('Le worker attend jusqu’à 15 minutes la fin des batchs actifs du PC cible. Le PC source n’est jamais arrêté. Les journaux et verrous métier sont conservés pour éviter les doublons d’ordres.')
def _follow(root,follow_tab,recovered_plan):
    with follow_tab:
        if st.button('Actualiser le suivi',key='t56_refresh'):st.rerun()
        if recovered_plan:
            st.session_state.setdefault('t56_follow_folder',recovered_plan[1]['folder'])
        follow_folder=st.text_input('Dossier de sauvegarde à suivre après rafraîchissement',
            key='t56_follow_folder',help='Dossier contenant manifest.json ; permet de retrouver les jobs déjà lancés.')
        paths=[p for p in st.session_state.get('t56_jobs',[]) if (Path(p)/'progress.json').is_file()]
        paths.extend(jobs.recent_external_jobs())
        if follow_folder.strip():
            external=Path(follow_folder).expanduser()/'journaux'/'jobs'
            if external.is_dir():
                paths.extend(str(p) for p in sorted(external.iterdir(),reverse=True)
                             if p.is_dir() and (p/'progress.json').is_file())
        stored=root/'backups'/'migration_jobs'
        if stored.is_dir():paths=list(dict.fromkeys([*paths,*[str(p) for p in sorted(stored.iterdir(),reverse=True) if p.is_dir()]]))[:30]
        paths=jobs.order_follow_jobs(paths)[:30]
        if paths and st.session_state.get('t56_follow') not in paths:
            st.session_state['t56_follow']=paths[0]
        if paths:
            from ihm.components.migration_progress import render_migration_progress
            render_migration_progress(paths)
        st.dataframe(jobs.catalog(root/'backups'/'migrations'),hide_index=True)
        from ihm.components.migration_cleanup import render_migration_cleanup
        render_migration_cleanup(root)
    pending=root/'.alpha_trade_restore_pending.json'
    if pending.exists():
        try:reason=json.loads(pending.read_text(encoding='utf-8')).get('reason')
        except (OSError,ValueError,AttributeError):reason=None
        if reason=='FILES_PENDING':
            st.warning('Bases restaurées et validées ; l’installation des fichiers reste à reprendre. Ne pas reprendre l’activité avant sa fin.')
        elif reason=='FILES_ROLLBACK_INCOMPLETE':
            st.error('Bases conservées, mais le retour des fichiers est incomplet. Examiner les dossiers du rapport avant toute nouvelle tentative.')
        elif reason=='RESTORE_FAILED_REVIEW_REQUIRED':
            st.error('Restauration interrompue : la base peut être incomplète. Relancer une restauration complète avant toute reprise opérationnelle.')
        else:
            st.warning('Ce projet a été restauré : vérifier les comptes, chemins, données et ordres avant une reprise manuelle. Ce message est informatif et ne bloque pas le moteur opérationnel.')


def restore_preview_requirements(folder,target,password,user,db_password,*,exclude_databases=False):
    """Explain unmet prerequisites without exposing or persisting credentials."""
    missing=[]
    if not folder.strip():missing.append('le répertoire contenant manifest.json')
    if len(password)<12:missing.append('le mot de passe des packages en haut de la page (12 caractères minimum)')
    if not target.strip():missing.append('le projet sur le PC cible')
    if not exclude_databases:
        if not user.strip():missing.append('l’utilisateur MySQL cible')
        if not db_password:missing.append('le mot de passe MySQL cible')
    return missing
