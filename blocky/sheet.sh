#!/bin/bash
# sheet.sh PART TIMELINE OUTDIR POINTS id id id id ...   quick contact sheets, three renders at once
P=$1 T=$2 O=$3 U=$4; shift 4; mkdir -p $O; rm -f $O/*.jpg; ids=("$@"); n=${#ids[@]}
for k in 0 1 2; do g=; for((i=k;i<n;i+=3));do g=$g,${ids[i]};done; [ -n "$g" ] && node "$(dirname "$0")/render.mjs" $P $T $O ${g#,} $U 2>&1|grep -v "s$" & done; wait
m=$(tr ',' '\n' <<<$U|wc -l); for((j=0;j<n;j+=4));do l=();for i in "${ids[@]:j:4}";do for((q=0;q<m;q++));do l+=($O/${i}_$q.jpg);done;done
cat "${l[@]}" | ffmpeg -y -loglevel error -f image2pipe -c:v mjpeg -i - -vf "scale=330:-1,tile=$((m*2))x$(((${#l[@]}+m*2-1)/(m*2)))" -frames:v 1 $O/sheet$((j/4)).jpg;done
