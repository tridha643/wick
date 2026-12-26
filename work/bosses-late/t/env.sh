# Sourced by the other scripts. WORK is your own scratch copy (mktemp -d); never the repo.
export PATH="$HOME/.blood/bin:$PATH"
T=$(cd "$(dirname "$0")" && pwd); REPO=${REPO:-$(cd "$T/../../.." && pwd)}
: "${WORK:?set WORK to a scratch folder, e.g. export WORK=\$(mktemp -d)}"
export REPO WORK T PY="${PY:-$HOME/.wick-py/bin/python}" ROM="${ROM:-$WORK/build/wick-knight}" OUT="${OUT:-$WORK/out}"
export PYTHONPATH="$T:$REPO/work/engine/tools" PYTHONDONTWRITEBYTECODE=1
mkdir -p "$OUT"
