# Metal opening for Waltz Work

Copy the files in this directory into a clean scratch directory and run from there with the matching v0.86 website checkout on disk.

    bash render.sh all /path/to/waltz-work-type-lab/dist

Choose `film`, `plates` or `macro` to render only that output. The script needs Python 3 with Pillow and RAQM, ImageMagick, g++ with OpenMP and FFmpeg with libx264. Budget 3 GB of RAM. Run in a clean working directory. Source files in the checkout are read only.

The script rasterizes real kerning and outlines from the Display variable TTF at 795 weight, 100 width, 50 roundness. The letter mask and both existing heat textures in the site's dist/heat folder drive a single displacement surface. Perspective rays, moving lights, shadow probes, a thermal emission gradient, lens bloom and focus create the close-up. The heat setting is an artistic interpretation of the metal surface.

The opening clip is 120 frames at 30 fps in BT.709, without sound. Macro stills 1/2 and 3/4 share projection, as do the two large single-line plates.
