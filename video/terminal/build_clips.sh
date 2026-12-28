#!/bin/bash
# Cut the posting clips from the terminal render and the Remotion inserts.
# usage: build_clips.sh S|V   (S = square 1080x1080 from term_s.mp4, V = vertical 1080x1920 from term_v.mp4)
set -e
K=$1; cd "$(dirname "$0")/../out"
T=term_$(echo $K | tr SV sv).mp4; D=clips_$(echo $K | tr SV sv); mkdir -p $D tmp_$K
# every piece ends up limited-range bt709 so the joins don't shift brightness (Remotion writes full range)
tag="-color_range tv -colorspace bt709 -color_primaries bt709 -color_trc bt709"
enc="-c:v libx264 -crf 18 -r 30 -an $tag"
term(){ ffmpeg -loglevel error -y -ss $2 -to $3 -i $T -vf "setparams=range=tv,format=yuv420p" $enc tmp_$K/$1; }
anim(){ ffmpeg -loglevel error -y ${3:+-t $3} -i $2 -vf "scale=in_range=pc:out_range=tv${4:+,$4},format=yuv420p" $enc tmp_$K/$1; }
hold(){ ffmpeg -loglevel error -y -i tmp_$K/$1 -vf "tpad=stop_mode=clone:stop_duration=$2" $enc tmp_$K/h_$1 && mv tmp_$K/h_$1 tmp_$K/$1; }
join(){ out=$1; shift; printf "file '%s'\n" "$@" > tmp_$K/j.txt; ffmpeg -loglevel error -y -f concat -safe 0 -i tmp_$K/j.txt $enc -movflags +faststart $D/$out; }
CHARTFX=""; [ $K = V ] && CHARTFX="crop=1080:1080:0:0,pad=1080:1920:0:420:color=0x0c0c0c"
anim cold.mp4 ${K}Cold.mp4; term main.mp4 9.9 14.163; anim flip.mp4 ${K}Flip.mp4 4.5; join 1_main.mp4 cold.mp4 main.mp4 flip.mp4
term ocean.mp4 14.163 23.578; hold ocean.mp4 1.4; join 2_ocean.mp4 ocean.mp4
term song.mp4 23.578 33.582; hold song.mp4 0.8; join 4_song.mp4 song.mp4
term tab.mp4 36.4 39.9; anim chart.mp4 ${K}Chart.mp4 "" "$CHARTFX"; join 5_sweep.mp4 tab.mp4 chart.mp4
term smi.mp4 0 4.583; hold smi.mp4 2.5; anim end.mp4 ${K}End.mp4; hold end.mp4 1; join 6_ecc.mp4 smi.mp4 end.mp4
rm -r tmp_$K
for f in $D/*.mp4; do printf "%-20s %s s\n" $f $(ffprobe -v error -show_entries format=duration -of csv=p=0 $f); done
