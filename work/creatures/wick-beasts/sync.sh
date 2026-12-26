# Apply exactly the changes the engine worker will receive to the scratch build.
set -eu
cd "$(dirname "$0")"
cp "${WICK:?set WICK to the project folder}"/*.blood rom/
cp ../knight_beasts.blood rom/
patch --batch --forward -d rom -p1 < ../knight.blood.patch
patch --batch --forward -d rom -p1 < ../lever.patch
