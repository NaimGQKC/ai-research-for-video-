. C:/Users/anaim/ai-video-work/env.sh
for k in 0 1 2 3 4; do L=$(tr -d '\r' < $W/p34/ids.txt | awk "NR%5==$k"); $P $R/harness/product/seam/p34_draft.py $L < /dev/null > $W/p34/draft_$k.log 2>&1 & done; wait; cat $W/p34/draft_?.log | grep -c "^DRAFT"; grep -h Error $W/p34/draft_?.log
echo DRAFTS DONE
