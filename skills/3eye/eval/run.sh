#!/bin/bash
# 3eye eval: each member solves 5 tasks in sequence, members run in parallel.
# Spends quota. Run it by hand (Kimi's terms forbid scripted batch use of the subscription).
# Usage: ./run.sh [member ...]   (default: codex kimi agy)
cd "$(dirname "$0")"
A=../ask.py
member() { m=$1
  python3 $A $m t1-logic.txt runs/t1 --timeout 420
  python3 $A $m t2-bug.txt runs/t2 --files intervals.py --timeout 420
  python3 $A $m t3-security.txt runs/t3 --files app.py --timeout 420
  python3 $A $m t4-needle.txt runs/t4 --files services.conf --timeout 420
  python3 $A $m t5-russian.txt runs/t5 --timeout 420
}
mkdir -p runs
for m in ${@:-codex kimi agy}; do member $m > runs/$m.log 2>&1 & done; wait
cat runs/*.log
echo "Grade the answers in runs/t*/ against KEY.md"
