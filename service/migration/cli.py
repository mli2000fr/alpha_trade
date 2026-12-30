"""Migration worker and portable interactive restore. Secrets travel on stdin."""
import argparse
from dataclasses import asdict
from datetime import datetime, timezone
import getpass
import json
import os
from pathlib import Path
import subprocess
import sys
import time

from . import engine, environment, inventory
from .mysql import Connection, DATABASES, MySQL
from .storage import atomic_json
from .profiles import FULL,US_DAILY,MODEL_ONLY,scope,payload_scope
from .tracking import Progress,ConsoleProgress,emit
from .locking import MigrationLockError,worker_identity
from .file_capture import failure_details


def worker_status(job,status,**fields):
    atomic_json(Path(job)/'progress.json',dict(status=status,updated_at=engine.utc(),**worker_identity(),**fields))


def adapter(request):
    options={k:request.get(k) or None for k in ('mysqldump','mysql')}
    if request.get('folder') and request['action'] in ('plan','restore','restore_files'):
        from .storage import open_manifest
        names=payload_scope(open_manifest(Path(request['folder'])/'manifest.json',request['password']))
    elif request['action']=='recover':
        from .storage import open_manifest,decrypted_input
        folder=Path(request['preimage'])
        doc=open_manifest(folder/'recovery.json',request['password'])
        with decrypted_input(folder,doc['recovery'],request['password']) as stream:
            names=payload_scope(json.load(stream))
    else:names=scope(request.get('backup_profile',FULL))
    # Keep the old constructor call contract for existing full-backup clients.
    if names!=DATABASES:options['database_names']=names
    if request.get('connections'):
        return MySQL({n:Connection(**request['connections'][n]) for n in names},**options)
    return MySQL.source(request['root'],**options)


def run_request(request,job,*,tracker=None):
    """No subprocess arguments or persistent request JSON contain credentials."""
    job=Path(job).resolve();job.mkdir(parents=True,exist_ok=True)
    cancel=lambda:(job/'cancel.request').exists()
    action=request['action'];password=request.get('password')
    tracker=tracker or Progress(job,action,mirror=request.get('output') if action=='export' else request.get('report_dir'))
    report=tracker.update
    if action in ('plan_model','import_model') or (action=='export' and request.get('backup_profile')==MODEL_ONLY):
        from . import model_only
        if request.get('exclude_databases'):
            raise ValueError('Le package modèle inclut uniquement la fiche model_training_batch.')
        db=MySQL.source(request['root'], database_names=('alpha_trade',), sql_tools=False)
        if action=='export':
            return model_only.export(request['root'],request['output'],password,db,request['selected_model'],
                                     cancel=cancel,on_progress=report)
        approved=None
        if action=='import_model':
            approved=request.get('approved_plan')
            if not approved:
                raise ValueError('Prévisualiser le modèle avant de l’importer.')
        result=model_only.transfer(request['root'],request['folder'],password,db,activate=request.get('activate',False),
                                   approved_plan=approved,cancel=cancel,on_progress=report)
        emit(report,'FINISHED')
        return result
    if action=='inventory':
        return inventory.preview(request['root'],on_progress=report,cancel=cancel,
            backup_profile=request.get('backup_profile',FULL),selected_model=request.get('selected_model'))
    if action=='verify':
        result=engine.verify(request['folder'],password,cancel=cancel,on_progress=report)
        emit(report,'FINISHED')
        return dict(status='VERIFIED',backup_id=result['id'],source_mode=result.get('source_mode'),
            backup_profile=result.get('backup_profile',FULL),databases=list(payload_scope(result)),
            data_policy=result.get('data_policy'))
    if action in ('plan_files_only','restore_files_only'):
        # Deliberately before adapter(): no MySQL client, credentials or connection.
        from .files_only import inspect_files_only,restore_files_only
        if action=='plan_files_only':
            result=inspect_files_only(request['folder'],request['target'],password,on_progress=report)
        else:
            deadline=time.monotonic()+int(request.get('wait_seconds',900))
            while inventory.quiescent(request['target'],allow_ui=False):
                engine.check_cancel(cancel)
                if time.monotonic()>=deadline:raise ValueError('Le PC cible est toujours utilisé : fichiers non restaurés')
                worker_status(job,'WAITING_FOR_TARGET_STOP');emit(report,'WAITING_FOR_TARGET_STOP');time.sleep(2)
            result=restore_files_only(request['folder'],request['target'],password,request['report_dir'],
                approved_plan=request['approved_plan'],cancel=cancel,on_progress=report)
        emit(report,'FINISHED');return result
    no_database=request.get('exclude_databases',False)
    if not isinstance(no_database,bool):raise ValueError('Option d’exclusion des bases invalide')
    if action=='recover':
        from .storage import open_manifest,decrypted_input
        folder=Path(request['preimage'])
        document=open_manifest(folder/'recovery.json',password)
        with decrypted_input(folder,document['recovery'],password) as stream:
            no_database=not payload_scope(json.load(stream))
    db=None if no_database else adapter(request)
    if db is not None:db.on_progress=report
    if action=='export':
        result=engine.export(request['root'],request['output'],password,db,cancel=cancel,on_progress=report,
            backup_profile=request.get('backup_profile',FULL),selected_model=request.get('selected_model'),
            exclude_databases=no_database)
        return dict(status='COMPLETE',folder=request['output'],backup_id=result['id'],source_mode='online',
            archived_file_versions_recovered=result.get('archived_file_versions_recovered',0),
            backup_profile=result.get('backup_profile',FULL),data_policy=result.get('data_policy'))
    if action=='plan':
        result=engine.inspect_restore(request['folder'],request['target'],password,db,on_progress=report,
            preserve_existing_venv=not bool(request.get('rebuild_venv',True)),
            skip_python_version_check=bool(request.get('skip_python_version_check',False)),
            exclude_databases=no_database)
        emit(report,'FINISHED');return result
    if action in ('restore','restore_files'):
        deadline=time.monotonic()+int(request.get('wait_seconds',900))
        while inventory.quiescent(request['target'],allow_ui=False):
            engine.check_cancel(cancel)
            if time.monotonic()>=deadline:raise ValueError('Le PC cible est toujours utilisé : restauration non commencée')
            worker_status(job,'WAITING_FOR_TARGET_STOP')
            emit(report,'WAITING_FOR_TARGET_STOP')
            time.sleep(2)
        if action=='restore':
            rebuild=bool(request.get('rebuild_venv',True))
            report=engine.restore(request['folder'],request['target'],password,db,request['report_dir'],
                approved_plan=request['approved_plan'],cancel=cancel,on_progress=tracker.update,
                skip_existing_backup=bool(request.get('skip_existing_backup',False)),
                preserve_existing_venv=not rebuild,
                skip_python_version_check=bool(request.get('skip_python_version_check',False)),
                exclude_databases=no_database)
        else:
            report=engine.restore_files(request['folder'],request['target'],password,db,request['report_dir'],
                cancel=cancel,on_progress=tracker.update)
            rebuild=report['preserve_existing_venv'] is False
        if rebuild:
            worker_status(job,'BUILDING_PYTHON')
            emit(tracker.update,'BUILDING_PYTHON')
            try:
                rebuild_venv(request['target'],report['source_requirements'],request['report_dir'],on_progress=tracker.update)
                report['python_environment']='REBUILT'
            except Exception:
                report['python_environment']='BUILD_FAILED_RETRY_REQUIRED'
            atomic_json(Path(request['report_dir'])/'restore-report.json',report)
        emit(tracker.update,'FINISHED',warning=report.get('python_environment')=='BUILD_FAILED_RETRY_REQUIRED')
        return report
    if action=='recover':
        return engine.recover(request['preimage'],password,db,request['report_dir'],cancel=cancel,expected_target=request['target'],on_progress=report)
    raise ValueError('Action de migration inconnue')


def rebuild_venv(target,requirements,report_dir,*,on_progress=None):
    """Create a NEW venv only, never delete/reuse an existing environment."""
    target=Path(target).resolve();venv=target/'.venv'
    engine.require_new_venv(target)
    import venv as venv_module
    emit(on_progress,item='Création du nouvel environnement Python')
    venv_module.EnvBuilder(with_pip=True).create(venv)
    python=venv/('Scripts/python.exe' if os.name=='nt' else 'bin/python')
    pinned=Path(report_dir)/'requirements-source.txt';pinned.write_text(requirements,encoding='utf-8')
    # pip diagnostics can include authenticated URLs from machine settings.
    # Persist only its return code, never raw stdout/stderr.
    emit(on_progress,item='Installation des dépendances aux versions sauvegardées')
    result=subprocess.run([str(python),'-m','pip','install','-r',str(pinned)],
        stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
    atomic_json(Path(report_dir)/'python-environment.json',dict(returncode=result.returncode,auto_start=False))
    if result.returncode:raise RuntimeError('Installation des dépendances échouée')


def interactive(action,*,backup_dir=None,target_dir=None):
    folder=Path(backup_dir or input('Répertoire de sauvegarde : ').strip()).resolve()
    password=getpass.getpass('Mot de passe de sauvegarde : ')
    if action=='verify':
        result=engine.verify(folder,password);print('Sauvegarde vérifiée :',result['id']);return
    target=Path(target_dir or input('Répertoire du projet cible : ').strip()).resolve()
    if action=='restore':
        from .storage import open_manifest
        available=payload_scope(open_manifest(folder/'manifest.json',password))
        exclude_databases=not available or input('Restaurer sans toucher aux bases de données ? [o/N] ').strip().lower()=='o'
        if not available:print('Cette sauvegarde ne contient pas de bases : restauration sans SQL.')
    else:
        from .storage import open_manifest,decrypted_input
        document=open_manifest(folder/'recovery.json',password)
        with decrypted_input(folder,document['recovery'],password) as stream:
            exclude_databases=not payload_scope(json.load(stream))
    dump=mysql=''
    connections={}
    if not exclude_databases:
        dump=input('Chemin de mysqldump.exe : ').strip()
        mysql=input('Chemin de mysql.exe : ').strip()
        user=input('Utilisateur MySQL local : ').strip()
        db_password=getpass.getpass('Mot de passe MySQL local : ')
        connections={n:asdict(Connection(user=user,password=db_password)) for n in DATABASES}
    stamp=datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ')
    job=folder/'journaux'/('restauration-'+stamp)
    request=dict(action='plan',folder=str(folder),target=str(target),password=password,
        connections=connections,mysqldump=dump,mysql=mysql,exclude_databases=exclude_databases)
    if action=='recover':
        request.update(action='recover',preimage=str(folder),report_dir=str(job))
        print('Récupération de l’état précédant une restauration interrompue.')
    else:
        request['rebuild_venv']=input('Recréer un nouvel environnement Python ? [O/n] (n : conserver le .venv cible) ').strip().lower()!='n'
        plan=run_console(request,job/'plan');print(json.dumps(plan,ensure_ascii=False,indent=2))
        request.update(action='restore',approved_plan=plan['fingerprint'],report_dir=str(job/'rapport'))
    print(('Bases locales conservées.' if exclude_databases else
        'Bases locales remplacées : '+', '.join(plan.get('target_database_names',DATABASES) if action!='recover' else ['selon le point de récupération'])+'.')
        +' Les services doivent rester arrêtés sur le PC cible.')
    if input('Saisir REMPLACER pour continuer : ').strip()!='REMPLACER':return
    result=run_console(request,job);print(json.dumps(result,ensure_ascii=False,indent=2))


def run_console(request,job):
    job=Path(job);job.mkdir(parents=True,exist_ok=True)
    tracker=ConsoleProgress(job,request['action'],mirror=request.get('report_dir'))
    try:return run_request(request,job,tracker=tracker)
    except BaseException as exc:
        if tracker.state['phase'] not in ('FAILED_ROLLED_BACK','FAILED_ROLLBACK_INCOMPLETE'):
            extra=dict(error_code=exc.code,owner_pid=exc.owner_pid) if isinstance(exc,MigrationLockError) else {}
            emit(tracker.update,'CANCELED' if isinstance(exc,InterruptedError) else 'FAILED',**extra)
        raise


def main(argv=None):
    parser=argparse.ArgumentParser(description='Migration complète Alpha Trade')
    parser.add_argument('action',nargs='?',choices=['restore','verify','recover'],default='restore')
    parser.add_argument('--request-stdin',action='store_true')
    parser.add_argument('--job-dir')
    parser.add_argument('--backup-dir',help='Répertoire de sauvegarde ; demandé si absent')
    parser.add_argument('--target-dir',help='Projet cible ; demandé si absent')
    args=parser.parse_args(argv)
    if not args.request_stdin:
        try:interactive(args.action,backup_dir=args.backup_dir,target_dir=args.target_dir)
        except Exception as exc:
            print(str(exc) if type(exc) is ValueError or isinstance(exc,MigrationLockError) else 'Opération échouée : '+type(exc).__name__);return 1
        return 0
    job=Path(args.job_dir).resolve()
    tracker=None
    try:
        request=json.load(sys.stdin)
        tracker=Progress(job,request.get('action'),mirror=request.get('output') if request.get('action')=='export' else request.get('report_dir'))
        worker_status(job,'STARTED',action=request.get('action'))
        result=run_request(request,job,tracker=tracker)
        atomic_json(job/'result.json',result)
        atomic_json(job/'progress.json',dict(status='FINISHED',updated_at=engine.utc()))
        return 0
    except BaseException as exc:
        # Never persist repr(request), SQL parameters or raw provider exceptions.
        report_progress={}
        try:
            if request.get('action') in ('restore','restore_files'):
                report_progress=json.loads((Path(request['report_dir'])/'progress.json').read_text(encoding='utf-8'))
        except (NameError,KeyError,OSError,ValueError):pass
        pending=report_progress.get('status')=='FILES_PENDING'
        public_message=getattr(exc,'public_message',None) or (
            str(exc) if type(exc) is ValueError or isinstance(exc,(MigrationLockError,engine.FileInstallError))
            else 'Consulter le rapport de phase ; aucune relance automatique.')
        atomic_json(job/'progress.json',dict(status='FILES_PENDING' if pending else 'CANCELED' if isinstance(exc,InterruptedError) else 'FAILED',
            error_type=type(exc).__name__,message=public_message,
            updated_at=engine.utc(),**failure_details(exc)))
        if tracker and tracker.state.get('phase') not in ('FAILED_ROLLED_BACK','FAILED_ROLLBACK_INCOMPLETE',
                                                        'FILES_PENDING','FILES_ROLLBACK_INCOMPLETE','DATABASE_CHECK_FAILED'):
            extra=dict(error_code=exc.code,owner_pid=exc.owner_pid) if isinstance(exc,MigrationLockError) else {}
            emit(tracker.update,'CANCELED' if isinstance(exc,InterruptedError) else 'FAILED',
                 failure_reason=public_message,**extra)
        return 1


if __name__=='__main__':sys.exit(main())
