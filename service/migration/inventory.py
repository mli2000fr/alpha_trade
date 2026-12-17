"""Explicit project inventory, including uncommitted source and all ML trees."""
import hashlib
import os
from pathlib import Path
import platform
import re
import subprocess
import time

SKIP_ROOT={'.git','.venv','.codex','.continue','.idea','.vscode','backups','tmp','htmlcov',
    '.pytest_cache','.ruff_cache','.hypothesis','.benchmarks','_norton_','catboost_info'}
SKIP_DIR={'__pycache__','.pytest_cache','.ruff_cache'}
TRANSIENT={'tmp','test_tmp','test-tmp','tests','smoke_tests','test-tmp','.locks'}


def database_filename(path):
    return bool(re.search(r'(?:\.(?:db|db3|sqlite|sqlite3)|-wal|-shm|-journal)$',Path(path).name,re.I))


def database_file(path):
    """Recognize local SQLite databases, including their journal sidecars."""
    path=Path(path)
    if database_filename(path):return True
    with path.open('rb') as stream:
        return stream.read(16)==b'SQLite format 3\x00'


def excluded(relative):
    parts=relative.parts
    if not parts or parts[0] in SKIP_ROOT or parts[0].startswith('.venv'):return True
    if any(p in SKIP_DIR for p in parts):return True
    if relative.name.startswith(('.alpha_trade_migration','.alpha_trade_restore')):return True
    if relative.name.endswith(('.pyc','.pid','.lock')):return True
    # Atomic JSON writers replace these short-lived siblings; they are not
    # committed data and can disappear between inventory and compression.
    if re.search(r'\.json\.[a-f0-9]{8,64}\.tmp$',relative.name) or relative.name.endswith('.json.tmp'):return True
    if parts[0]=='artifacts' and len(parts)>1:
        if parts[1] in TRANSIENT|{'backups','migration_jobs'}:return True
        if relative.name in ('service_state.json','heartbeat.json'):return True
    return False


def category(relative):
    p=relative.parts
    if p[0]=='artifacts' and len(p)>1 and p[1].startswith('models'):return 'modeles'
    if p[0] in ('config','conf','prompt','prompts') or len(p)==1 and (relative.name.startswith('.env') or relative.suffix in ('.yaml','.yml','.toml','.ini')):return 'configuration'
    if p[0] in ('artifacts','outputs','log','logs','analyst_research'):return 'etats-et-archives'
    return 'application'


def scan(root,*,on_progress=None,cancel=None,include=None):
    root=Path(root).resolve();result={k:[] for k in ('application','configuration','modeles','etats-et-archives')}
    pending=[root];files=0;size=0;directories=0;last_tick=-1.
    def tick(current,force=False):
        nonlocal last_tick
        if cancel and cancel():raise InterruptedError('Inventaire interrompu')
        now=time.monotonic()
        if on_progress and (force or now-last_tick>=.5):
            on_progress(None,item=current.relative_to(root).as_posix(),files_done=files,
                processed_bytes=size,inventory_files=files,inventory_bytes=size,
                directories_done=directories,unit='fichiers inventoriés',checkpoint=force)
            last_tick=now
    while pending:
        current=pending.pop();directories+=1;tick(current)
        with os.scandir(current) as entries:
            for entry in entries:
                relative=(current/entry.name).relative_to(root)
                if excluded(relative) or include is not None and not include(relative):continue
                # Scandir caches attributes. Check each ancestor and entry for
                # links instead of resolving every single file through Windows.
                junction=entry.is_junction() if hasattr(entry,'is_junction') else Path(entry.path).is_junction()
                if entry.is_symlink() or junction:raise ValueError('Lien/jonction à traiter avant sauvegarde : '+str(relative))
                if entry.is_dir(follow_symlinks=False):pending.append(Path(entry.path));continue
                if not entry.is_file(follow_symlinks=False):raise ValueError('Fichier spécial non pris en charge')
                stat=entry.stat(follow_symlinks=False)
                result[category(relative)].append(dict(path=relative.as_posix(),size=stat.st_size,mtime_ns=stat.st_mtime_ns))
                files+=1;size+=stat.st_size
                if files%128==0:tick(current)
    tick(root,force=True)
    for records in result.values():records.sort(key=lambda r:r['path'])
    return result


def validate_portable_names(entries,*,cancel=None):
    from .storage import validate_relative_name
    for records in entries.values():
        for index,row in enumerate(records):
            if index%1024==0 and cancel and cancel():raise InterruptedError('Inventaire interrompu')
            try:validate_relative_name(row['path'])
            except ValueError as exc:
                raise ValueError(f"Fichier non portable à corriger avant sauvegarde : {row['path']} ({exc})") from exc


def preview(root,*,on_progress=None,cancel=None,backup_profile='full',selected_model=None):
    """Only metadata leaves this function; no SQL or provider dependency."""
    from . import environment
    from .tracking import emit
    emit(on_progress,'INVENTORY_SCAN')
    from .profiles import US_DAILY,scope,file_included,selected_config,policy_summary
    scope(backup_profile)
    include=None
    if backup_profile==US_DAILY:
        selected_config(root,selected_model)
        include=lambda path:file_included(path,selected_model)
    entries=scan(root,on_progress=on_progress,cancel=cancel,include=include)
    validate_portable_names(entries,cancel=cancel)
    names=[r['path'] for records in entries.values() for r in records]
    emit(on_progress,'ENVIRONMENT_INVENTORY')
    captured=environment.capture(root,names,on_progress=on_progress,cancel=cancel)
    emit(on_progress,'FINISHED')
    return dict(status='INVENTORIED',packages=[dict(package=k,fichiers=len(v),octets=sum(f['size'] for f in v))
        for k,v in entries.items()],variables=captured['variables'],
        **({'data_policy':policy_summary(selected_model,root)} if backup_profile==US_DAILY else {}))


def installed_versions(root):
    import sys
    proc=subprocess.run([sys.executable,'-m','pip','freeze','--all'],capture_output=True,text=True,cwd=root,check=True)
    # Local editable paths are not valid installation requirements on another PC.
    requirements=[]
    unportable=0
    for line in proc.stdout.splitlines():
        if not line or line.startswith('#'):continue
        if not re.fullmatch(r'[A-Za-z0-9_.-]+==[A-Za-z0-9_.+!-]+',line):
            unportable+=1;continue
        requirements.append(line)
    return dict(python=platform.python_version(),system=platform.system(),machine=platform.machine(),
        requirements='\n'.join(requirements)+'\n',unportable_requirement_count=unportable)


def running_processes(root,*,allow_ui=True):
    """Only actual batch workers block restore; UI and schedulers may stay open."""
    import psutil
    root=Path(root).resolve();result=[]
    for process in psutil.process_iter(['pid','name','cmdline','exe']):
        if process.pid==os.getpid():continue
        try:
            cmd=process.info['cmdline'] or []
            joined=' '.join(cmd).replace('\\','/')
            exe=process.info['exe'] or ''
            belongs=(bool(exe) and Path(exe).resolve().is_relative_to(root)) or str(root).replace('\\','/').casefold() in joined.casefold()
            if not belongs:
                try:belongs=Path(process.cwd()).resolve().is_relative_to(root)
                except (psutil.AccessDenied,psutil.NoSuchProcess):pass
            if not belongs:continue
            name=(process.info['name'] or '').lower()
            if 'python' not in name:continue
            arguments=[str(arg).casefold() for arg in cmd[1:]]
            batch_worker=('--batch' in arguments or '--batch-name' in arguments or
                          any('collect_yahoo_analyst_snapshots.py' in arg for arg in arguments))
            if batch_worker:result.append(dict(pid=process.pid,name=process.info['name']))
        except psutil.NoSuchProcess:continue
        except (psutil.AccessDenied,OSError):continue  # A vanished/inaccessible process is not a confirmed batch.
    return result


def enabled_tasks(root):
    """Read-only scheduler inventory. No disabling tasks or watcher services."""
    if os.name!='nt':return []
    script=r'''$ErrorActionPreference='Stop'; $r=$env:ALPHA_MIGRATION_SCAN_ROOT; $out=@();
    Get-ScheduledTask | ForEach-Object { $t=$_; if($t.State -eq 'Running') {
      foreach($a in $t.Actions) { if(($a.Execute -like "$r*") -or ($a.Arguments -like "*$r*") -or ($a.WorkingDirectory -like "$r*")) {
        $out+=@{task=($t.TaskPath+$t.TaskName);name='batch planifié en cours'};break
      }}
    }}; ConvertTo-Json -InputObject $out -Compress'''
    p=subprocess.run(['powershell','-NoProfile','-NonInteractive','-Command',script],capture_output=True,timeout=30,
        text=True,encoding='utf-8',errors='replace',env=dict(os.environ,ALPHA_MIGRATION_SCAN_ROOT=str(Path(root).resolve())))
    if p.returncode:raise ValueError('Inventaire des tâches Windows inaccessible ; vérifier les droits')
    import json
    return json.loads(p.stdout or '[]')


def quiescent(root,*,allow_ui=True):
    return running_processes(root,allow_ui=allow_ui)+enabled_tasks(root)
