# human/ - realistic 3D people for the scenes

- `bake.py` builds a person (body, face, clothes, hair, expressions, skeleton) from the CC0 MakeHuman data files; `people.py` is the cast.
- `human.js` puts a person in a three.js scene with the same moves as the blocky characters, plus hands that reach for a point.
- `stills.mjs` makes the pictures used inside scenes (portraits, phone photo, concert crowd); `view.mjs` previews one person.

`human/people/` is generated and not kept in git. To rebuild it, download the data with `npm pack ara3d-data@1.4.0`, unpack it, then:

    python human/bake.py UNPACKED/package/assets human/people
    node human/stills.mjs
