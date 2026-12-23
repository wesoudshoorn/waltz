# Fold

An orange rule runs under the name and turns into the end of a folded sheet. Turn the sheet edge-on and the rule becomes the W. The camera passes close enough to see the tiny radius on the central plateau, then pulls back until the W occupies its position in WORK.

Run these commands in this directory with the common film assets `history/` and `raw.so` prepared. The script builds its own C++17 rasterizer on first run.

```sh
export PYTHONPATH="$PWD/..:$PWD/../..:${PYTHONPATH:-}"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
/usr/bin/python3 fold.py proof
/usr/bin/python3 fold.py
```

Both lines use the production Waltz Work Display outlines at weight 940. A search on the font’s width axis brings the two lines to a common optical measure at the same cap height. The renderer samples the W perimeter from the font, maps the face by arc length along the four strokes, and projects the folded geometry with hidden surface removal. Only the exposed section receives orange ink. The W and three trailing contours in the close-up use vector outlines. Eleven temporal samples per frame and a shorter shutter during the pullback keep the contours distinct.

The silent master is 144 frames at 30 fps. Sound cues fall on the 150 BPM grid. The underline draws on beat two, folding begins on beat three, the W locks on beat six and the close-up begins around beat seven. It pulls back through beats nine and ten. The W registers in WORK on beat eleven and the white ink returns on beat twelve.
