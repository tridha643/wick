# Checks and builds the working copy, then prints how full banks 0 and 1 are (limits 4000 and 8000).
export PATH="$HOME/.blood/bin:$PATH"; cd "${WORK:?set WORK to your copy of the project}"; blood check 2>&1 | head -40; blood run 2>&1 | head -20
grep "code_end\|home_end" build/wick-knight.sym
