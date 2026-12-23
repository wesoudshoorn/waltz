# Archive studies

The silent masters are square 1080p at 30 fps. Use palimpsest.wav with palimpsest.mp4 and register-lock.wav with register-lock.mp4. The alternate register.mp4 uses register.wav.

## Reproducing the masters

Set FILM to the absolute path of development-display/film in a full Git checkout. Run the following from an empty working directory with these Python sources. The initial preparation step is optional if the history and raw.so from the third film edit are already here.

```sh
bash "$FILM/prepare-beam.sh"
export PYTHONDONTWRITEBYTECODE=1
export PYTHONPATH="$FILM"
export OPENBLAS_NUM_THREADS=1
/usr/bin/python3 palimpsest.py render
/usr/bin/python3 register_lock.py render
/usr/bin/python3 register.py render
python review.py
```

Omit the render argument for proof sheets. press.py supplies the common square camera and exposure sampler. review.py checks decoded frame counts, loop differences and ten frames per second of the final output.

## Palimpsest

A 144-frame darkroom experiment. The opening and closing movements cross the same physical point on the NP 28 image with the same camera speed. Six virtual paper prints, each centered on the registered A in the reference set, arrive in shortening intervals. The torn opening aligns the original painted beam photo with Display 0.88’s Beam A at weight 540, feature ss11. These overlays use the native proportions and retain mismatches with the source. Texture, paper edges, grease pencil and loupe are simulated. The photographs are existing project material.

## Register

One K for each of the 13 compiled builds in the project’s film archive. These are genuine font releases, several of which have the same K. They all use weight 710 with common cap height. Red groups Huta through 0.71, blue groups 0.80 through 0.85, black groups 0.86 and 0.88 in the locked edit. The three visible stamps pick out Huta 5.1, 0.80 and 0.88 in that order. The earlier radial experiment splits the 13 releases into two six-member ink groups around a central black proof instead.

## Research

Written production notes and interviews informed the following choices. No external visual or audio samples were incorporated.

- [Prologue, Se7en](https://prologue.com/portfolio-item/se7en/) — let the image behave like a processed physical print.
- [Elastic, Between the World and Me](https://vimeo.com/650887518) — give paper texture and irregular tears a role in the edit.
- [Patrick Clair, True Detective](https://www.commarts.com/project/9553/true-detective-titles) — allow a slow double exposure time to resolve.
- [DIA, Nuits Sonores](https://dia.tv/project/nuits-sonores/) — give type fragments an independent musical pulse.
- [Studio Dumbar, DEMO 2019](https://studiodumbar.com/work/demo) — build the choreography around the type itself.
- [Studio Dumbar, DEMO 2025](https://studiodumbar.com/work/demo-2025) — contrast airy sound and dense texture.
