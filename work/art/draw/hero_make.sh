cd "$(dirname "$0")"; P=${PY:-python3}; BLOOD=${BLOOD:-$HOME/.blood/bin/blood}; set -e
$P export_hero.py >/dev/null; $P export_arms.py | tail -1 | cut -c1-300; cd ..; $BLOOD run >/dev/null
($BLOOD test 2>&1 | tail -3) & cd draw; ($P verify_hero.py | tail -1) & ($P verify_arms.py | grep "compared\|8)\|9)" | cut -c1-300) & wait
