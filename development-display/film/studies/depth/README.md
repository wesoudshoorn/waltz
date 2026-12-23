# OPÓR and Pleat
These two silent 1080 square masters use the shipped Waltz Work Display 0.88 through the film’s HarfBuzz binding and glyph outline callbacks. The recordings are 30 fps. The sound designer’s files can be mastered separately.

## Render

Use the main film dependencies plus a C++17 compiler. From an empty output directory, run `bash /path/to/depth/build.sh` to generate two proof sheets. Add `render` for high quality silent MP4s. If this source lives outside the main repository, set WALTZ_ROOT to the path containing its dist and development-display folders.

## OPÓR

The Polish word for resistance has four counters an imaginary camera can pass through. A square O turns into a portal, a P shifts the vanishing point, and a round Ó makes a second O legible despite the acute. Each letter holds a different native font variation, repeated 13 times into depth. The camera changes direction halfway through. A double box pass approximates defocus before temporal supersampling. A good stop frame for a cover is 0.30 s or 3.93 s.

- O uses weight 850, width 106, roundness 0.
- P uses weight 760, width 120, roundness 50.
- Ó uses weight 925, width 111, roundness 60.
- R uses weight 840, width 114, roundness 50.
- The 144-frame loop traverses the counters at 0.9, 2.1, 3.3 and 4.5 seconds.

## Pleat

A printed sheet folds until the section itself is the W. The 3D mesh samples the W at weight 850 and width 120. The mechanism is an imagined folding sculpture. Its two faces carry WALTZ and WORK at a common cap height and weight 940, solving for each word’s width with the actual width axis. The software renderer projects the mesh, shades its metal and ink separately, then samples four exposures per frame. A perspective-to-orthographic move resolves into the letter. The reverse uses the same printing in its reading direction, so the broadside becomes a continuous loop.

- The 132-frame loop latches the fold at 1.4 s, lifts into the W at 2.2 s and unfolds by 4.1 s.
- For the cover, use 1.75 s for a three-quarter view or 2.3 s for the clean W.
