#!/bin/bash
# Record the real terminal session: each command's output and timing, via util-linux `script`.
set -e
cd ~/work/bitflip
OUT=${OUT:-video/terminal/rec}
C=${C:-76}; R=${R:-21}
mkdir -p $OUT
PY=~/work/efference/.venv/bin/python
export TERM=xterm-256color COLUMNS=$C LINES=$R
cmds=(
  "nvidia-smi --query-gpu=name,memory.total,ecc.mode.current --format=csv"
  "python live.py --name model.layers.3.self_attn.o_proj.weight --index 3770604"
  "python live.py --name model.embed_tokens.weight --index 36763752 --no-before"
  "python live.py --name model.embed_tokens.weight --index 11247741 --no-before --tokens 26"
  "${LAST:-python analyze.py results/sweep.jsonl | head -20}"
)
i=0
for c in "${cmds[@]}"; do
  real=${c//python /$PY }
  real=${real//nvidia-smi/\/usr\/lib\/wsl\/lib\/nvidia-smi}
  printf '%s\n' "$c" > $OUT/$i.cmd
  script -q -T $OUT/$i.tm -O $OUT/$i.log -c "stty cols $C rows $R; $real" > /dev/null
  i=$((i+1))
done
echo recorded $i
