# waits for the P46 job (its output file is $1), then the practice tests, size first (docs 56, 57)
. C:/Users/anaim/ai-video-work/env.sh
until sed -n '/of 17 /,$p' "$1" | grep -q " 2026"; do sleep 60; done
LS_QUANT=8 bash $R/harness/overnight/run_p44.sh p53q8 p53_q8_ 4
LS_QUANT=4 LS_QGROUP=32 bash $R/harness/overnight/run_p44.sh p53q4 p53_q4_ 4
for j in "p51 p51_ 8" "p49 p49_ 12" "p50 p50_ 16" "p48 p48_sharp 4"; do bash $R/harness/overnight/run_p44.sh $j; done; date
