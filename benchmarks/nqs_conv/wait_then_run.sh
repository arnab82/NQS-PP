#!/bin/bash
cd "$(dirname "$0")/.."
until [ -f mps_pp/cmp4/done ] && grep -q "^RESULT" tdvp/run_j4_full.log 2>/dev/null; do sleep 60; done
exec ./nqs_conv/run_conv.sh
