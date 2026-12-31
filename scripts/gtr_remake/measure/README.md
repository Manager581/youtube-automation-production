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

## Sound

`../sound.py OUT_DIR` builds it from `assets/gtr_remake/sound_recipe.json` (which sound where, how loud) and `sound_targets.json` (what the finished original measures). Then `../build.py --mux`.

| step | script |
|---|---|
| hold a sound or film against the original: spots that stick out, deep end, punch of the hits, grit, whistles, pictures | `sound_check.py FILE [--pic OUT.png T0 T1]` |
| what the Mac's own recogniser hears, window by window (compare the original's list with ours) | `swiftc -O ear.swift -o ear`, then `ear 1.0 0.5 FILE...` |
| measure the original again | `../sound_targets.py ref.wav` |
| new voice takes (syllables must then be picked again) | `../voice_takes.py` |

What the rejected first version taught (owner, 2026-12-31; the rebuild was approved the same day, "Sounds good"):
- Tones made in numpy sound cheap even when every number fits. Use studio recordings, the clips' own sound, a real or cloned voice.
- Loudness, the delivery checks and two likeness scores all liked the rejected version. What told them apart: hiss against steady tone, spots that stick out, the rhythm of the deep end.
- What sounds like growling engines before the drop is a deep voice; the first half is a rough voice over a gritty record, not a clean beat.
- One drum owns the lowest octave (an 808 on our chords' notes, the original's moments and lengths); everything else is cut below 72 Hz. Kick and bass loop together had been beating against each other.
- Check loops against each other note by note before stacking them: one was in another key, one bass note rubbed for three beats.
- GarageBand's library may be used inside your own soundtrack, not passed on as files. iMovie's sounds and the MMAudio and F5 weights are for non-commercial use only.
