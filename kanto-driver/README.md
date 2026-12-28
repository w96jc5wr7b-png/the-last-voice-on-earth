# Kanto Driver

3D driving game sa browser: tumanggap ng booking, sunduin at ihatid ang pasahero, kumita, at bumili ng sasakyan. May parking at expressway mode rin.

Buksan sa local: `python3 -m http.server` sa loob ng folder na ito, tapos `http://localhost:8000`.

- `index.html` - screens, HUD at dashboard
- `js/models.js` - geometry builder, textures, mga sasakyan
- `js/worlds.js` - siyudad, parking lot, expressway, at traffic
- `js/game.js` - controls, physics, booking, tunog, camera
- `js/three.min.js` - three.js r160 (MIT)

Ang progress ay naka-save sa browser (localStorage).
