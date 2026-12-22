"""Informazioni sul commit online e sul momento del rilascio (pagina /version)."""
import json
import os
import subprocess
from functools import lru_cache
from pathlib import Path

from django.utils import timezone
from django.utils.dateparse import parse_datetime

BASE_DIR = Path(__file__).resolve().parent.parent
BUILD_INFO = Path(__file__).resolve().parent / "build_info.json"
REPO_URL = os.environ.get("REPO_URL", "https://github.com/vittoriopolto/dartinvaders")

# Momento in cui questo processo è partito: serve come ripiego se non c'è il file del build.
STARTED_AT = timezone.now()


def _git(*args):
    try:
        out = subprocess.run(
            ["git", *args], cwd=BASE_DIR, capture_output=True, text=True, timeout=3, check=True
        )
        return out.stdout.strip()
    except Exception:
        return ""


@lru_cache(maxsize=1)
def get_version_info():
    """Calcolata una volta sola per processo.

    Il commit arriva, in ordine, da: variabile RENDER_GIT_COMMIT, file build_info.json
    (scritto da build.sh a ogni rilascio), git locale. L'ora del rilascio è quella del
    build; se manca, si mostra l'ora di avvio del servizio.
    """
    info = {}
    try:
        info = json.loads(BUILD_INFO.read_text())
    except Exception:
        pass

    commit = os.environ.get("RENDER_GIT_COMMIT") or info.get("commit") or _git("rev-parse", "HEAD")
    message = info.get("message") or (_git("log", "-1", "--format=%s", commit) if commit else "")
    committed_at = parse_datetime(
        info.get("committed_at") or (_git("log", "-1", "--format=%cI", commit) if commit else "")
    )
    deployed_at = parse_datetime(info.get("deployed_at") or "")

    return {
        "commit": commit,
        "short": commit[:7],
        "message": message,
        "committed_at": committed_at,
        "deployed_at": deployed_at or STARTED_AT,
        "deployed_label": "Rilasciato" if deployed_at else "Servizio avviato",
        "commit_url": f"{REPO_URL}/commit/{commit}" if commit and REPO_URL else "",
    }
