export PATH="$HOME/.blood/bin:$PATH"
D=$(cd "$(dirname "$0")/.." && pwd)
cd $D/wick-beasts/rom && blood check 2>&1 | tail -20 && blood run 2>&1 | tail -5; cd $D/wick-knight && python3 banks.py $D/wick-beasts/rom | tail -5
grep -E " (think_hopper|beast_aim)$" $D/wick-beasts/rom/build/wick-knight.sym
