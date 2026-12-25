# waits for the P46 job (its output file is $1), then runs the practice tests P48 to P51 one after the other (docs 56, 57)
. C:/Users/anaim/ai-video-work/env.sh
until sed -n '/of 17 /,$p' "$1" | grep -q " 2026"; do sleep 60; done
for j in "p48 p48_sharp 4" "p51 p51_ 8" "p49 p49_ 12" "p50 p50_ 16"; do bash $R/harness/overnight/run_p44.sh $j; done; date
