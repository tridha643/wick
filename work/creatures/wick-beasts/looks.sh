PY=$(cat ../wick-run/py.path)
while read -r a; do echo "== $a"; $PY look.py $a 2>&1 | tail -24; done <<'X'
hopper 120 80
tough_hopper 120 80
charger 140 80
tough_charger 140 80 420
spitter 130 80
shield_bearer 100 80
tough_shield_bearer 100 80
wisp 130 40
diver 100 20
dropper 90 20 400
tough_dropper 90 20 500
acolyte 110 80
gunner 140 80
ringer 120 80
lunger 110 80
X
