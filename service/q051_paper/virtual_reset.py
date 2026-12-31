"""Reset only virtual ledgers. Never remove the PAPER pilot, selections or backtests."""

import hashlib
import logging
import os
import re
from contextlib import ExitStack, contextmanager
from dataclasses import dataclass
from pathlib import Path
from tempfile import NamedTemporaryFile

import yaml
from filelock import FileLock, Timeout

from common.config_loader import resolve_config_path
from common.q051_paper import ROOT
from common.virtual_portfolios import DEFAULT_CAPITAL, MODES, TRACKED, journal, settings, validate_capital
from service.paper_reset.guard import check_available

BASE = ROOT / "artifacts" / "q051_paper"
STAGING = ".vr-pending"
SOURCES = {"p2-signals-v1", "p3b-signals-v1", "virtual-signals-v1"}
STEMS = {journal(Path("."), mode, DEFAULT_CAPITAL).name for mode in (*MODES.values(), *TRACKED)}
STEMS.update({"e28-pair-v1", "e42-risk-v1", "e110-observation-v1", "e110-panel-v1", "e110-validation-v1", "e110-validation-v2", "e110-validation-v3"})
LOG = logging.getLogger(__name__)


def virtual_directory(name):
    return name in SOURCES or re.sub(r"-[0-9]+c$", "", name) in STEMS


def _direct(path):
    if path.is_symlink() or path.is_junction():
        raise ValueError(f"Les liens et jonctions sont interdits pour {path.name}.")


def _check_stage(base):
    if os.path.lexists(base / STAGING):
        raise RuntimeError(f"Réinitialisation incomplète. Vérifiez le dossier {base / STAGING}.")


@contextmanager
def exclusive(base, *, timeout=0):
    _direct(base.parent)
    _direct(base)
    base.parent.mkdir(parents=True, exist_ok=True)
    path = base.parent / ".virtual-portfolios.lock"
    _direct(path)
    try:
        lock = FileLock(path, timeout=timeout)
        lock.acquire()
    except Timeout as exc:
        raise RuntimeError("Publication ou réinitialisation en cours. Réessayez après sa fin.") from exc
    try:
        _check_stage(base)
        yield
    finally:
        lock.release()


@contextmanager
def publication(base):
    """Keep both virtual phases together. PAPER prediction can proceed without virtual output."""
    with ExitStack() as stack:
        try:
            stack.enter_context(exclusive(base, timeout=5))
        except (RuntimeError, ValueError, OSError):
            LOG.warning("Publication virtuelle suspendue. La sélection PAPER continue.", exc_info=True)
            yield False
        else:
            yield True


@dataclass(frozen=True)
class Preview:
    capital: float
    folders: int
    files: int
    revision: str


def _inventory(base, raw):
    _direct(base.parent)
    _direct(base)
    folders = {}
    revision = hashlib.sha256(raw)
    for folder in sorted(base.iterdir()) if base.exists() else ():
        if not virtual_directory(folder.name):
            continue
        _direct(folder)
        if not folder.is_dir():
            raise ValueError(f"Dossier virtuel attendu pour {folder.name}.")
        revision.update(folder.name.encode())
        folders[folder] = []
        for path in sorted(folder.iterdir()):
            _direct(path)
            if not path.is_file() or not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}\.json", path.name):
                raise ValueError(f"Fichier inattendu dans {folder.name}. Aucun nettoyage effectué.")
            stat = path.stat()
            revision.update(f"{path.name}:{stat.st_size}:{stat.st_mtime_ns}:{stat.st_ino}".encode())
            folders[folder].append(path.name)
    view = Preview(
        settings(yaml.safe_load(raw)).capital, len(folders), sum(map(len, folders.values())), revision.hexdigest()
    )
    return view, folders


def preview():
    _check_stage(BASE)
    return _inventory(BASE, resolve_config_path().read_bytes())[0]


def _config(raw, amount):
    # Replace just the literal scalar. Preserve comments, CRLF and vault placeholders.
    text = raw.decode("utf-8")
    node = yaml.compose(text, Loader=yaml.SafeLoader)
    for name in ("us_pipeline", "virtual_portfolios", "initial_capital"):
        if not isinstance(node, yaml.MappingNode):
            raise ValueError("Configuration virtuelle invalide.")
        found = [v for k, v in node.value if k.value == name]
        if len(found) != 1:
            raise ValueError(f"Clé absente ou répétée dans la configuration virtuelle ({name}).")
        node = found[0]
    if not isinstance(node, yaml.ScalarNode) or not re.fullmatch(
        r"[0-9_.]+", text[node.start_mark.index : node.end_mark.index]
    ):
        raise ValueError("Le capital doit être un nombre explicite dans la configuration.")
    new = text[: node.start_mark.index] + f"{amount:.2f}" + text[node.end_mark.index :]
    expected = yaml.safe_load(raw)
    expected["us_pipeline"]["virtual_portfolios"]["initial_capital"] = amount
    if yaml.safe_load(new) != expected or settings(yaml.safe_load(new)).capital != amount:
        raise ValueError("Modification de configuration ambiguë.")
    return new.encode("utf-8")


def _commit(path, raw, new):
    with NamedTemporaryFile(dir=path.parent, delete=False) as out:
        tmp = Path(out.name)
        try:
            out.write(new)
            out.flush()
            os.fsync(out.fileno())
        except BaseException:
            out.close()
            tmp.unlink(missing_ok=True)
            raise
    try:
        if path.read_bytes() != raw:
            raise ValueError("Configuration modifiée entre-temps. Recommencez.")
        tmp.replace(path)
    finally:
        tmp.unlink(missing_ok=True)


def reset(amount, *, confirmed, expected):
    if confirmed is not True:
        raise ValueError("Confirmez la suppression des historiques virtuels.")
    amount = validate_capital(amount)
    with exclusive(BASE):
        check_available()
        path = resolve_config_path()
        _direct(path)
        raw = path.read_bytes()
        view, folders = _inventory(BASE, raw)
        if view != expected:
            raise ValueError("Les journaux ou la configuration ont changé. Vérifiez le nouveau bilan.")
        new = _config(raw, amount)
        stage = BASE / STAGING
        stage.mkdir(parents=True)
        moved = []
        try:
            for folder, names in folders.items():
                _direct(folder)
                target = stage / folder.name
                folder.rename(target)
                moved.append(folder)
                _direct(target)
                if sorted(p.name for p in target.iterdir()) != names:
                    raise ValueError("Le contenu des journaux a changé.")
                for name in names:
                    _direct(target / name)
                    (target / name).stat()
            check_available()
            _commit(path, raw, new)
        except BaseException:
            for folder in reversed(moved):
                (stage / folder.name).rename(folder)
            stage.rmdir()
            raise
        # The new capital is committed. Never recursively delete an unknown file.
        try:
            for folder, names in folders.items():
                target = stage / folder.name
                _direct(target)
                for name in names:
                    (target / name).unlink()
                target.rmdir()
            stage.rmdir()
        except OSError as exc:
            raise RuntimeError(f"Capital enregistré, suppression incomplète. Vérifiez {stage}.") from exc
        return view.files
