#!/bin/bash
# Downloads the people and motion capture used by human/ into human/assets (not committed).
# Props: Quaternius, CC0. People: Microsoft Rocketbox Avatar Library, Copyright (c) 2020 Microsoft, MIT License; GLB build by codepawl on Hugging Face.
cd "$(dirname "$0")"; mkdir -p assets/a assets/m assets/p; B=https://huggingface.co/datasets/codepawl
A="male-adult-20 male-adult-03 male-adult-06 male-adult-07 male-adult-14 male-adult-04 business-male-01 business-male-02 business-female-01 business-female-04 female-adult-01 female-adult-05 female-adult-08 female-adult-15 female-child-01"
M="m-idle-neutral-03 m-idle-nervous-02 m-idle-angry-02 m-gestic-talk-excited-01 m-gestic-talk-cool m-gestic-listen-angry-01 m-cheer-01 m-cheer-03 m-cheer-04 m-cheer-05 m-claphands-01 m-claphands-02 m-wave-01 m-wave-02 m-gestic-shrug-01 m-gestic-shrug-02 m-dancing-cool m-dancing-silly m-gestic-laugh-extreme m-gestic-laugh-low m-drink-idle m-gestic-presentation-right-01 m-idle-stretch-arms-01 m-idle-scratch-head-01 f-cheer-01 f-cheer-04 f-claphands-01 f-idle-neutral-03 f-gestic-talk-excited-01"
P="cars/SportsCar cars/Taxi cars/SUV publictransport/Bus buildings/Building1_Large buildings/Building2_Large buildings/Building3_Big buildings/Building4 modularstreets/Streetlight_Single modularstreets/TrafficLight texturedfantasynature/Tree furniture/Plant"
{ for a in $A; do echo "$B/rocketbox-avatars-glb/resolve/main/objects/$a/$a.glb assets/a/$a.glb"; done
  for m in $M; do echo "$B/rocketbox-motions-glb/resolve/main/objects/$m/$m.glb assets/m/$m.glb"; done
  for a in $P; do i=${a/\//__}; echo "$B/quaternius-glb/resolve/main/objects/$i/$i.glb assets/p/${a#*/}.glb"; done
  echo "$B/rocketbox-avatars-glb/resolve/main/LICENSES.md assets/LICENSES.md"; } | xargs -P 6 -L1 bash -c '[ -s "$1" ] || curl -sfL --retry 5 --retry-delay 3 -o "$1" "$0" || echo "failed $1"'
