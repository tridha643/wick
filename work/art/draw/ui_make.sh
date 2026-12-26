cd "$(dirname "$0")"; P=${PY:-python3}; BLOOD=${BLOOD:-$HOME/.blood/bin/blood}; set -e
$P export_ui.py; cd ..; $BLOOD run >/dev/null; cd draw; $P verify_ui.py
