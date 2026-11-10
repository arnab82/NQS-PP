#!/bin/bash
# compare.sh -- NetKet vs NQS-PP on the same ansatz and budget. Writes results.csv (one line per code and case).
cd "$(dirname "$0")"
echo "code,L,J2,alpha,iters,nsamples,nparams,E_per_site,err,var_per_site,train_s,s_per_iter" > results.csv
for c in "4 0.0 4 300 1000" "4 0.5 4 300 1000" "6 0.0 8 300 2000" "6 0.5 8 300 2000"; do
    ./ours_run.sh $c 2>&1 | grep '^RESULT' | cut -d, -f2- >> results.csv
    .venv/bin/python netket_run.py $c 2>&1 | grep '^RESULT' | cut -d, -f2- >> results.csv
    tail -2 results.csv
done
