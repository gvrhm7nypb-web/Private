seq 0 31 | sort -R --random-source=<(yes) | xargs -P4 -I{} ../vo/ve/bin/python prep.py {} 32
ls fr2 | wc -l; echo PREPDONE
