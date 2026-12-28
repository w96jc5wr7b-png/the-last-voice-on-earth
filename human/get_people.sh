#!/bin/bash
# get_people.sh DIR   downloads the avatars and motion capture that the films use (Microsoft Rocketbox, MIT) into DIR/av and DIR/mo
cd "$(dirname "$0")"; D=$1; H=https://huggingface.co/datasets/codepawl; mkdir -p $D/av $D/mo
names(){ cat *.js | grep -oE "'[a-z]+(-[a-z]+)+(-[0-9]+)?'" | tr -d "'" | sort -u; }
names | grep -E '^(male|female|business|security|sports|pilot)-.*-[0-9]+$' | xargs -P 5 -I{} sh -c "[ -s $D/av/{}.glb ] || curl -sfL --retry 8 --retry-all-errors --retry-delay 5 $H/rocketbox-avatars-glb/resolve/main/objects/{}/{}.glb -o $D/av/{}.glb || echo missing {}"
{ names | grep -E '^[mf]-'; echo m-gestic-laugh-loud; } | sort -u | xargs -P 5 -I{} sh -c "[ -s $D/mo/{}.glb ] || curl -sfL --retry 8 --retry-all-errors --retry-delay 5 $H/rocketbox-motions-glb/resolve/main/objects/{}/{}.glb -o $D/mo/{}.glb || echo missing {}"
