#!/usr/bin/env bash
# Eseguito da Render a ogni deploy.
set -o errexit

pip install -r requirements.txt

# Registra commit e ora del rilascio per la pagina /version.
# Se qualcosa va storto non blocca il rilascio: la pagina ripiega su git.
python - <<'PY' || true
import datetime
import json
import os
import subprocess


def git(*args):
    try:
        out = subprocess.run(["git", *args], capture_output=True, text=True, timeout=5, check=True)
        return out.stdout.strip()
    except Exception:
        return ""


commit = os.environ.get("RENDER_GIT_COMMIT") or git("rev-parse", "HEAD")
info = {
    "commit": commit,
    "message": git("log", "-1", "--format=%s", commit) if commit else "",
    "committed_at": git("log", "-1", "--format=%cI", commit) if commit else "",
    "deployed_at": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"),
}
with open("core/build_info.json", "w") as f:
    json.dump(info, f)
PY

python manage.py collectstatic --no-input
python manage.py migrate --no-input

# Crea l'utente admin al primo deploy (la versione gratuita di Render non ha la Shell).
# Se l'utente esiste già il comando fallisce e lo ignoriamo.
if [ -n "$DJANGO_SUPERUSER_USERNAME" ] && [ -n "$DJANGO_SUPERUSER_PASSWORD" ]; then
  python manage.py createsuperuser --no-input || true
fi
