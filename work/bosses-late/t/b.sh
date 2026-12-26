#!/bin/sh
export PATH="$HOME/.blood/bin:$PATH"; cd /tmp/late; python3 t/join.py && blood check 2>&1 | head -${1:-50} && blood run 2>&1 | tail -5 && python3 t/banks.py /tmp/late | tail -12
