# The two foundry studies

These are original CGI constructions. The maker’s seal is an imagined object, as is the combination lock. Neither is archival evidence. Both use the actual Waltz Work Display 0.88 font for every letter and numeral. The supplied roller rail, lighting, movement, metal grain and shading are generated from scratch.

## Render

From an empty working directory, with Python 3, NumPy, SciPy, Pillow built with RAQM, g++ with OpenMP and FFmpeg with libx264, run

    bash /path/to/render.sh /path/to/dist/WaltzWorks-Display.ttf both

The script outputs silent BT.709 1080 × 1080 H.264 MP4 loops at 30 fps. Use “relief” or “detent” as the second argument to render one. Set PROOF=1 for 432 px motion tests. Set THREADS for the CPU thread count. The two-pass workflow caches approximately 460 MB of linear depth and normal data in the working directory. After a completed build, render individual frames by passing a study name, width, start frame, exclusive end frame, frame step and samples per frame to draw.

    ./draw relief 1080 70 71 1 4 | ffmpeg -f rawvideo -pix_fmt rgb24 -s 1080x1080 -i - -frames:v 1 still.png

## Relief

An extreme close-up of the left leg lets the first moving reflection trace the cutter’s shoulder. A lens pull reveals the A at about 2.3 seconds. A copper reflection moves over it, then we sink into the flat crown. The 4.8-second loop crosses black. Use frame 70 for the poster.

The relief is a physical height field generated from A.beam, selected using ss11 at weight 733, width 100 and roundness 50. Small raised letters from the same TTF follow the rim. The texture combines subsurface pits, circumferential machining marks, cast grain, scratches and a smoother polished top. Perspective rays find the raised surface, then secondary height samples supply contact shadows. Reflected strip lights, a depth-dependent circle of confusion and highlights are composited in linear light.

## Detent

Five rollers latch from 1930S to STEEL to WALTZ and return in four seconds. The front row is filled black. Secondary characters on the other rows are debossed and left more reflective. Each drum carries nine cells made from the same typeface at weight 870, width 82 and roundness 50. The surfaces rotate about a shared shaft while the camera makes three progressively more dramatic passes. The first two groups lock in opposite order and the final reset is synchronous. The motion returns to its starting angle and light state across the seam. Use frame 82 for the poster.

The first sequence starts at 0.23 seconds. Catches fall at 0.83, 0.90, 0.97, 1.04 and 1.11. The second starts at 1.47, with catches at 2.07, 2.14, 2.21, 2.28 and 2.35. All wheels release at 3.12 and settle together at 3.74 seconds. The renderer intersects the cylindrical metal parts and maps the cut depth and enamel from the glyph masks around their true angular positions. Eight shutter samples at speed and four at rest control temporal aliasing.
