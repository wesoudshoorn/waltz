# Pull Your Weight and Temper

Render from this folder using the same dependencies as the film. The scripts locate the site root above them, then load the released Display TTF, raw.cpp and faces.py. They compile two local shared objects. No website or previous film footage is sampled.

```bash
/usr/bin/python3 render.py pull
/usr/bin/python3 render.py temper
/usr/bin/python3 timings.py
```

The two square 1080p masters are silent. Attach the corresponding scores to the review encodes. To inspect specific frames without encoding the film, supply a list of frame numbers after the name, for example `/usr/bin/python3 render.py temper 0 7 19 28 41 52 79 83 95 104`.

## Pull Your Weight · 120 frames

Four independent punches displace a light word at frames 8, 14, 18 and 21. The spacing follows the metrics of the light and heavy runs. On 40 and 49, the letters pull two more rows into view. On 65, the bottom line loads the weight master, and the inks reverse. The remaining travel is set by the actual stem of the I in WEIGHT. Its black fills the frame at 107 and 108 before the small sign returns.

## Temper · 138 frames

The alternate barred I is the mechanical hinge. LOST and MY arrive on 19 and 28. TEMPER rises on 41 as a die cut with individually offset glyphs. The exclamation marks climb on 45, 48 and 51. The blue stock gives way to red at 82, the two halves of the punchline arrive on 91 and 95, then the slips fly out of register. A rotation of the surviving I links the last frame to the first. The print texture is computed from the ink layers and paper coordinates in ink.cpp.
