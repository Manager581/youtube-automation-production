# Measuring the original, and holding our film against it

Numbers only leave this folder: they go to `assets/gtr_remake/measured/` and from there into `assets/gtr_remake/camera_path.json`, which `fx.py`, `day.py` and `night.py` follow.
The original (Instagram DeaZL1lo3La) is kept locally at `output/gtr_remake/reference/ref.mp4`. That folder is git-ignored: never commit, upload or cut from it.

| step | script | writes |
|---|---|---|
| how car, sky and ice ride in each shot | `cam4.py SHOT` (564, 608, ... 853) | `c4_ref_SHOT.json` |
| light and softness of every frame | `reflv.py` | `lv_ref.json` |
| hand-held drift of the street, bob of the typing hands | `drift.py WHO VIDEO A B REGION`, then `mkday.py` | `dr_*.json`, `day.json` |
| brightness of OUR calm frames | `calm.py` | `calm_our.json` |
| everything into one file | `mkpath.py` | `camera_path.json` |

`tw_ref_*.npy`: rows of roof, mirrors, lamps, plate and bumper in the shots with the climbing camera (648, 668, 853).

**New car or new stills:** the original's numbers stay. Run `calm.py`, then `mkpath.py`, then `../build.py --redo=485-867` and `../build.py --mux`.
**Compare:** `compare.py` (length, cuts, rhythm, light, loudness), `sheets.py FILE TAG` (whole film in five sheets, original above, ours below; written to the local reference folder).
