# Waltz Work · Type in motion

Run `bash build.sh` with the same prerequisites as ../storyboard. Only work in a full checkout. The build places seven new clips and the nine-scene review reel in .build/frames, along with three keyframes for each new study. The individual Fox and Fold clips and stills already shipped with board 01. Nothing is published automatically.

The live shot list in dist/motion/storyboard/demo-shots.js gives still indices and in/out lengths in 30 fps frames. Use `node check.cjs` from here to validate the published board and the matching Playground settings. The first board remains at motion/storyboard/first.html.

All artwork uses the shipped Display 0.88 font. The archive overlay comes from the project's beam registration. The blue cover portrait comes from the existing poster assets. Overtime, Night Shift and Split are demonstration designs. Individual shots have sound and the film has a continuous stereo master and nine MP4 chapters.

MASS has a constant 250 px cap height. At weight 800 it spans 669 to 980 px as width changes from 80 to 125. WALTZ uses a fixed 680/92. Matched outlines interpolate for a few frames between discrete cuts for the film. The output lands on the real OpenType choices. In Split the clock uses equal cells for the figures. The font has no tabular figure setting. The Playground links offer editable starting points. Its weight control steps by ten, so the Overtime masthead uses 950 there and 945 in the film. The two Night Shift strips have different widths in the poster. The editor applies one width per sample.
