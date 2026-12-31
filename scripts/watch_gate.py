#!/usr/bin/env python3
"""watch_gate.py v2 — the render-level WATCH gate. It grades the RENDERED PIXELS and the RENDERED AUDIO BUSES (stems), never the
spec, and it FAILS CLOSED: an unmeasurable check is a FAIL, a missing reference is a refusal, and every input is sha-bound.
  calibrate:  --calibrate --video REF.webm --vo-stem REF_vocals.wav [--nonvo-stem REF_no_vocals.wav] --out style_profile.json
              (measures the reference with the SAME code; every threshold below comes from that profile)
  gate:       --video CUT.mp4 --spec EDIT.json --mix MIX.json --manifest SHOTS.json --lane lane.json --profile style_profile.json
              --mix-report CUT_mix_report.json [--plate CUT_plate.mp4] [--json OUT.json]
  ref-selftest: --ref-selftest --video REF --vo-stem ... --profile ... (the reference must PASS its own render-level checks)
Checks (render-measured unless marked spec): replay_s (pHash runs), longest_static_s, motion_mean, speech_frac (VAD on the VO
stem), dead_air (VAD gaps; a designed hold must be CARRIED by the non-VO bus), line_off_speaker (spec+manifest; ORB on-camera
lines included), foley_cover (foley stem level per slot), text_min_px + text_animated (render minus plate), text_count (>=1 in the
hook), card_cadence (scene changes inside the card window), music_hole_s (non-VO stem level), text_hits (sfx stem onsets at each
measured text appearance), look_outliers (MAD within set, look_event segments excluded) + sharpness, density (transitions per
10 s bucket vs the reference buckets), cut_on_word (cuts vs whisper word onsets on the VO stem), speaker_change_cut (spec+manifest),
music_arc (section automation has >=3 levels on the raw music stem). Writes JSON with sha256 of every input + 4 fps strips.
VIDEOS WITHOUT A NARRATOR (2026-12-31, owner: "i don't have a delivery check for a voice over, thee's no voice ove in the original video"):
  calibrate:  --calibrate --no-voice --video REF.mp4 --t1 SECONDS --note "owner's words" --out profile.json   (REFUSED if whisper hears speech in the reference)
  gate:       --video CUT.mp4 --lane lane.json --profile profile.json     (lane.json must say "voice": "none"; the render must be free of speech too)
  The voice, script and cast checks are reported as N/A with the reason. In their place the render is compared with its reference frame by
  frame: length, hard cuts, change curve, brightness curve, loudness, holes in the sound. The bar for both curves is the reference against
  itself moved by 2 frames. A lane with a narrator cannot use this: speech in the render or a lane without "voice": "none" FAILS."""
import argparse, hashlib, json, os, re, subprocess, sys
import numpy as np
from scipy.fft import dctn
def sha(p):
    h = hashlib.sha256(); h.update(open(p, "rb").read()); return h.hexdigest()
def probe(p): return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p], capture_output=True, text=True).stdout.strip() or 0)
def frames(video, fps, w, h, pix="gray", t0=None, dur=None):
    cmd = ["ffmpeg", "-v", "error"] + (["-ss", str(t0)] if t0 is not None else []) + (["-t", str(dur)] if dur else []) + ["-i", video, "-vf", f"fps={fps},scale={w}:{h}", "-pix_fmt", pix, "-f", "rawvideo", "-"]
    raw = subprocess.run(cmd, capture_output=True).stdout; ch = 1 if pix == "gray" else 3; n = len(raw) // (w * h * ch)
    return np.frombuffer(raw[: n * w * h * ch], dtype=np.uint8).reshape(n, h, w, ch).squeeze()
# ---------- picture ----------
def motion_per_sec(video, fps=4, w=160, h=90):
    fr = frames(video, fps, w, h).astype(np.float32); d = np.abs(np.diff(fr, axis=0)).mean(axis=(1, 2)) if len(fr) > 1 else np.zeros(0)
    return [float(d[i * fps:(i + 1) * fps].mean()) for i in range(len(d) // fps)] if len(d) >= fps else [float(d.mean()) if len(d) else 0.0]
def static_run(per_sec, thr):
    best = cur = 0
    for m in per_sec: cur = cur + 1 if m < thr else 0; best = max(best, cur)
    return best
def phashes(video, fps=4):
    fr = frames(video, fps, 32, 32).astype(np.float32); out = []
    for f in fr:
        d = dctn(f, norm="ortho")[:8, :8].flatten()[1:]; out.append(np.packbits(d > np.median(d)).tobytes())
    return out
def hamming(a, b): return int(bin(int.from_bytes(a, "big") ^ int.from_bytes(b, "big")).count("1"))
def replay_runs(hashes, fps=4, min_s=1.5, max_ham=2, min_gap_s=1.0):
    """runs of >= min_s whose frames match (hamming<=max_ham, same offset) an EARLIER stretch of the render = the viewer sees it twice."""
    n = len(hashes); need = int(min_s * fps); hits = []; used = np.zeros(n, bool)
    for i in range(n):
        if used[i]: continue
        for j in range(0, i - int(min_gap_s * fps)):
            if hamming(hashes[i], hashes[j]) > max_ham: continue
            k = 0
            while i + k < n and j + k < i and hamming(hashes[i + k], hashes[j + k]) <= max_ham: k += 1
            if k >= need:
                hits.append({"t": round(i / fps, 2), "dur": round(k / fps, 2), "repeats": round(j / fps, 2)}); used[i:i + k] = True; break
    return hits
def scene_times(video, th, t0=0.0, dur=None):
    cmd = ["ffmpeg", "-hide_banner", "-ss", str(t0)] + (["-t", str(dur)] if dur else []) + ["-i", video, "-vf", f"select='gt(scene,{th})',showinfo", "-f", "null", "-"]
    err = subprocess.run(cmd, capture_output=True, text=True).stderr
    return sorted(float(m) for m in re.findall(r"pts_time:\s*([0-9.]+)", err))
def look_stats(video, segs, man, fps=2):
    fr = frames(video, fps, 96, 54, "rgb24").astype(np.float32); luma = fr.mean(axis=(1, 2, 3)) / 255; con = fr.std(axis=(1, 2, 3)) / 255; sat = (fr.max(axis=3) - fr.min(axis=3)).mean(axis=(1, 2)) / 255
    per = []
    for sg in segs:
        i0, i1 = int(sg["t_in"] * fps), max(int(sg["t_in"] * fps) + 1, int(sg["t_out"] * fps)); m = man.get(sg.get("split_of", sg["shot"]), {})
        per.append({"shot": sg["shot"], "set": m.get("set", "?"), "event": bool(m.get("look_event") or sg.get("look_event")), "v": [float(luma[i0:i1].mean()), float(con[i0:i1].mean()), float(sat[i0:i1].mean())]})
    return per
def mad_outliers(per, k=3.5):
    out = []
    for st in set(p["set"] for p in per):
        grp = [p for p in per if p["set"] == st and not p["event"]]
        if len(grp) < 4: continue
        arr = np.array([p["v"] for p in grp]); med = np.median(arr, axis=0); mad = np.median(np.abs(arr - med), axis=0) * 1.4826 + 1e-3
        out += [p["shot"] for p, row in zip(grp, arr) if np.any(np.abs(row - med) / mad > k)]
    return out
def sharpness(video, fps=2):
    import cv2
    fr = frames(video, fps, 480, 270); return [float(cv2.Laplacian(f, cv2.CV_32F).var()) for f in fr]
# ---------- audio ----------
def load_mono(p, sr=16000):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-ac", "1", "-ar", str(sr), "-f", "f32le", "-"], capture_output=True).stdout
    return np.frombuffer(raw, dtype=np.float32), sr
def frame_db(y, sr, hop_s=0.05):
    hop = int(sr * hop_s); n = len(y) // hop; f = y[: n * hop].reshape(n, hop); return 20 * np.log10(np.sqrt((f ** 2).mean(axis=1)) + 1e-9)
def vad(stem, hop_s=0.05, min_gap_s=0.3):
    y, sr = load_mono(stem); db = frame_db(y, sr, hop_s); floor = np.percentile(db, 10); thr = max(floor + 15, -50)
    act = db > thr; gap = int(min_gap_s / hop_s); i = 0
    while i < len(act):   # close short gaps (inter-word)
        if not act[i]:
            j = i
            while j < len(act) and not act[j]: j += 1
            if j - i <= gap and i > 0 and j < len(act): act[i:j] = True
            i = j
        else: i += 1
    return act, hop_s
def longest_gaps(act, hop_s):
    gaps = []; i = 0
    while i < len(act):
        if not act[i]:
            j = i
            while j < len(act) and not act[j]: j += 1
            gaps.append((round(i * hop_s, 2), round((j - i) * hop_s, 2))); i = j
        else: i += 1
    return sorted(gaps, key=lambda g: -g[1])
def words_from(stem):
    import whisper; r = whisper.load_model("base").transcribe(stem, fp16=False, word_timestamps=True)
    return [(w["word"].strip(), float(w["start"]), float(w["end"])) for s in r["segments"] for w in s.get("words", [])]
def onsets(stem):
    import librosa; y, sr = load_mono(stem); return [float(t) for t in librosa.onset.onset_detect(y=y, sr=sr, units="time", backtrack=False)], y, sr
def buckets(times, t1, w=10.0): return [sum(1 for t in times if b <= t < b + w) for b in np.arange(0, t1, w)]
# ---------- videos without a narrator ----------
NARRATED = {"speech_frac": "voice track", "dead_air": "voice track", "cut_on_word_rate": "voice track", "line_off_speaker": "script", "speaker_change_cut_rate": "script", "action_on_word_rate": "script", "host_halo": "cast",
            "foley_cover": "voice track (foley is graded against it)", "text_count": "script (text pops)", "text_hits": "script (text pops)", "camera_kinds": "narrated reference's list of moves", "look_outliers": "cast and sets"}
def has_sound(video): return bool(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "a", "-show_entries", "stream=index", "-of", "csv=p=0", video], capture_output=True, text=True).stdout.strip())
def spoken(video):
    """what a listener would hear as speech: whisper segments with words in them that it is more sure about than not"""
    import whisper; r = whisper.load_model("base").transcribe(video, fp16=False, condition_on_previous_text=False)
    return [s["text"].strip() for s in r["segments"] if s.get("no_speech_prob", 0) < 0.6 and s.get("avg_logprob", 0) > -1.0 and re.search(r"[^\W\d_]{2,}", s["text"])]
def curves(video, fps):
    """per frame: how much the picture changes (log) and how bright it is"""
    fr = frames(video, fps, 54, 96).astype(np.float32); return np.log1p(np.abs(np.diff(fr, axis=0)).mean(axis=(1, 2))), fr.mean(axis=(1, 2))
def alike(a, b): n = min(len(a), len(b)); return round(float(np.corrcoef(a[:n], b[:n])[0, 1]), 3)
def loudness(video):
    t = subprocess.run(["ffmpeg", "-hide_banner", "-i", video, "-vn", "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr.split("Summary:")[-1]; g = lambda k: re.search(k + r":\s+(-?[0-9.]+)", t); i, r = g("I"), g("LRA"); return (float(i.group(1)), float(r.group(1))) if i and r else (None, None)
def holes(video, lu=20):
    """seconds of sudden near-silence in the finished sound (at least half a second, lu dB under the median)"""
    db = frame_db(*load_mono(video), 0.1); med = float(np.median(db[db > -80])) if np.any(db > -80) else -80.0; out = run = 0
    for x in db < med - lu: run = run + 1 if x else 0; out += 5 if run == 5 else 1 if run > 5 else 0
    return round(out * 0.1, 1)
def rate_of(video):
    n, d = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=r_frame_rate", "-of", "csv=p=0", video], capture_output=True, text=True).stdout.strip().split("/"); return round(float(n) / float(d), 3)
def same_cut(cuts, others, tol): return [round(c, 2) for c in cuts if not any(abs(c - o) <= tol for o in others)]
def twin_profile(a):
    if not has_sound(a.video): print("watch_gate REFUSED: --no-voice, but the reference has no sound track, so nobody can say whether there is speech in it"); return None
    words = spoken(a.video)
    if words: print("watch_gate REFUSED: --no-voice, but there is speech in the reference:", words[:5]); return None
    fps = rate_of(a.video); ch, li = curves(a.video, fps); i, r = loudness(a.video)
    return {"voice": "none", "voice_evidence": {"heard_by": "whisper base", "spoken_segments": 0}, "voice_note": a.note, "twin": {"fps": fps, "frames": len(li), "cuts": [round(c, 3) for c in scene_times(a.video, 0.30)], "change": [round(float(x), 3) for x in ch], "light": [round(float(x), 1) for x in li], "min_change_r": alike(ch[2:], ch[:-2]), "min_light_r": alike(li[2:], li[:-2]), "bar": "the reference against itself moved by 2 frames", "lufs": i, "lra": r, "holes_s": holes(a.video), "tol": {"cut_frames": 1, "lufs": 1.0, "lra": 2.0}}}
def twin_checks(a, P, chk, na):
    """the render next to the video it was made after"""
    for n, w in NARRATED.items(): na(n, f"needs a {w}; this format has none (profile voice=none, proven on the reference)")
    T = P["twin"]; loud = has_sound(a.video); words = spoken(a.video) if loud else ["(no sound track: cannot be checked)"]; chk("speech_in_render", words[:5], not words, "none, like the reference", "a video with a narrator must go through the narrated checks")
    ch, li = curves(a.video, T["fps"]); fps = rate_of(a.video); chk("length_frames", [len(li), fps], len(li) == T["frames"] and fps == T["fps"], f"== {T['frames']} at {T['fps']} fps", "same length as the reference, frame for frame")
    cuts = scene_times(a.video, 0.30); tol = (T["tol"]["cut_frames"] + 0.5) / T["fps"]; miss = same_cut(T["cuts"], scene_times(a.video, 0.10), tol); chk("hard_cuts", miss, not miss, f"every hard cut of the reference {[round(c, 2) for c in T['cuts']]} within {T['tol']['cut_frames']} frame", f"cuts the render does not have; its own hard cuts: {[round(c, 2) for c in cuts]}")
    r = alike(ch, T["change"]); chk("change_curve_r", r, r >= T["min_change_r"], f">= {T['min_change_r']} ({T['bar']})", "the rhythm of the picture: how much it changes from frame to frame")
    r = alike(li, T["light"]); chk("light_curve_r", r, r >= T["min_light_r"], f">= {T['min_light_r']} ({T['bar']})", "flashes and dark frames where the reference has them")
    i, g = loudness(a.video); chk("loudness", [i, g], i is not None and abs(i - T["lufs"]) <= T["tol"]["lufs"] and abs(g - T["lra"]) <= T["tol"]["lra"], f"{T['lufs']} LUFS +-{T['tol']['lufs']}, range {T['lra']} +-{T['tol']['lra']}", "as loud and as dynamic as the reference")
    h = holes(a.video) if loud else None; chk("sound_holes_s", h, h is not None and h <= T["holes_s"], f"<= {T['holes_s']} (reference)", "near-silence of half a second or more in the finished sound")
# ---------- calibrate ----------
def calibrate(a):
    dur = probe(a.video); ms = motion_per_sec(a.video); thr = float(np.percentile(ms, 15))
    if a.no_voice:
        V = twin_profile(a)
        if V is None: return 2
        trans = scene_times(a.video, 0.10, 0, a.t1); prof = {"source": a.video, "video_sha": sha(a.video), "window_s": a.t1, "duration": dur, "motion_mean": round(float(np.mean(ms)), 2), "motion_p15": round(thr, 2), "longest_static_s": static_run(ms, thr), "transitions": len(trans), "transitions_per_10s": buckets(trans, a.t1),
            "replay_runs": replay_runs(phashes(a.video)), "sharpness_median": round(float(np.median(sharpness(a.video))), 1), "tolerances": {"static_x": 1.5, "motion_x": 0.5, "density_x": 0.8, "sharp_x": 0.5}, **V}
        json.dump(prof, open(a.out, "w"), indent=1); print(json.dumps({k: v for k, v in prof.items() if k != "twin"}, indent=1)); print("twin:", {k: v for k, v in prof["twin"].items() if k not in ("change", "light")}); return 0
    act, hop = vad(a.vo_stem); gaps = longest_gaps(act, hop)
    cuts = scene_times(a.video, 0.30, 0, a.t1); trans = scene_times(a.video, 0.10, 0, a.t1); words = words_from(a.vo_stem); starts = [w[1] for w in words]
    cow = round(sum(1 for c in cuts if any(abs(c - s) <= 0.12 for s in starts)) / len(cuts), 2) if cuts else 0
    hashes = phashes(a.video); rep = replay_runs(hashes); sh = sharpness(a.video)
    per = [{"shot": f"c{i}", "set": "ref", "event": False, "v": None} for i in range(0)]
    prof = {"source": a.video, "video_sha": sha(a.video), "vo_stem": a.vo_stem, "vo_stem_sha": sha(a.vo_stem), "window_s": a.t1, "duration": dur,
            "motion_mean": round(float(np.mean(ms)), 2), "motion_p15": round(thr, 2), "longest_static_s": static_run(ms, thr),
            "speech_frac": round(float(act.mean()), 3), "longest_gap_s": gaps[0][1] if gaps else 0, "gaps_top3": gaps[:3],
            "hard_cuts": len(cuts), "transitions": len(trans), "transitions_per_10s": buckets(trans, a.t1), "cut_on_word_rate": cow,
            "replay_runs": rep, "sharpness_median": round(float(np.median(sh)), 1),
            "text_min_frac_h": 0.15, "text_min_frac_h_source": "hook_event_ledger: pops fill ~15% of frame height (not measurable without a plate)",
            "tolerances": {"static_x": 1.5, "motion_x": 0.5, "speech_x": 1.1, "gap_x": 1.25, "density_x": 0.8, "cut_on_word_x": 0.8, "sharp_x": 0.5, "look_k": 3.5, "foley_under_vo_db": 12, "hole_lu": 20}}
    if a.nonvo_stem:
        y, sr = load_mono(a.nonvo_stem); db = frame_db(y, sr, 0.1); prof["nonvo_dyn_range_db"] = round(float(np.percentile(db, 95) - np.percentile(db, 5)), 1); prof["nonvo_stem_sha"] = sha(a.nonvo_stem)
    json.dump(prof, open(a.out, "w"), indent=1); print(json.dumps(prof, indent=1)); return 0
# ---------- gate ----------
def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--calibrate", action="store_true"); ap.add_argument("--ref-selftest", action="store_true"); ap.add_argument("--video", required=True); ap.add_argument("--vo-stem"); ap.add_argument("--nonvo-stem"); ap.add_argument("--out"); ap.add_argument("--t1", type=float, default=45.0); ap.add_argument("--no-voice", action="store_true", help="calibrate on a reference without a narrator"); ap.add_argument("--note", default="", help="who said this format has no voice, in their words")
    ap.add_argument("--spec"); ap.add_argument("--mix"); ap.add_argument("--manifest"); ap.add_argument("--lane"); ap.add_argument("--profile"); ap.add_argument("--mix-report"); ap.add_argument("--plate"); ap.add_argument("--json"); ap.add_argument("--hook-window", type=float, default=45.0)
    a = ap.parse_args()
    if a.calibrate: return calibrate(a)
    if not a.profile or not os.path.exists(a.profile): print("watch_gate REFUSED: --profile (calibrated reference style profile) is required"); return 2
    P = json.load(open(a.profile)); T = P["tolerances"]; checks = []; shas = {"video": sha(a.video), "profile": sha(a.profile)}
    def chk(name, val, ok, thr, why, level="render"): checks.append({"check": name, "value": val, "threshold": thr, "verdict": "PASS" if ok else "FAIL", "level": level, "why": why})
    dur = probe(a.video); hw = min(a.hook_window, dur)
    # --- render-only checks (also what the reference self-test runs) ---
    rep = replay_runs(phashes(a.video)); rs = round(sum(r["dur"] for r in rep), 2)
    chk("replay_s", rs, rs == 0, "== 0", f"seconds the viewer sees frames already shown (pHash runs >=1.5 s): {rep[:5]}")
    ms = motion_per_sec(a.video); thr = P["motion_p15"]; st = static_run(ms, thr); st_max = max(2.5, P["longest_static_s"] * T["static_x"])
    chk("longest_static_s", st, st <= st_max, f"<= {st_max:.1f} (ref {P['longest_static_s']} x{T['static_x']})", "seconds where almost nothing moves read as a frozen frame")
    mm = round(float(np.mean(ms)), 2); chk("motion_mean", mm, mm >= T["motion_x"] * P["motion_mean"], f">= {T['motion_x'] * P['motion_mean']:.2f}", "picture energy vs the reference")
    trans = scene_times(a.video, 0.10, 0, hw); cuts = scene_times(a.video, 0.30, 0, hw); b = buckets(trans, hw); rb = P["transitions_per_10s"][: len(b)]; floor = [round(T["density_x"] * x, 1) for x in rb]
    chk("density_per_10s", b, all(x >= f for x, f in zip(b, floor)), f">= {floor} (ref {rb} x{T['density_x']})", "edit events per 10 s in the hook, bucket by bucket, measured on the render like the reference")
    sh = sharpness(a.video); shm = round(float(np.median(sh)), 1); chk("sharpness_median", shm, shm >= T["sharp_x"] * P["sharpness_median"], f">= {T['sharp_x'] * P['sharpness_median']:.1f} (ref {P['sharpness_median']})", "a soft upscale reads as unfinished")
    if P.get("voice") == "none":   # no narrator: compare with the reference frame by frame, and stop here
        lane = json.load(open(a.lane)) if a.lane and os.path.exists(a.lane) else None
        if not a.ref_selftest:
            if lane is None: print("watch_gate REFUSED: --lane required"); return 2
            shas["lane"] = sha(a.lane); chk("lane_voice", lane.get("voice"), lane.get("voice") == "none", '== "none"', "only a lane that says it has no narrator may use a profile without one", "lane")
        twin_checks(a, P, chk, lambda n, why: checks.append({"check": n, "value": None, "threshold": "N/A", "verdict": "N/A", "level": "format", "why": why}))
        return finish(a, checks, shas, dur, P, lane)
    # VO stem: either given, or taken from the mix report
    MR = json.load(open(a.mix_report)) if a.mix_report and os.path.exists(a.mix_report) else {}
    stem = lambda k: (MR.get("stems", {}).get(k) or {}).get("path")
    vo_stem = a.vo_stem or stem("vo"); nonvo = a.nonvo_stem or stem("nonvo")
    if vo_stem and os.path.exists(vo_stem):
        shas["vo_stem"] = sha(vo_stem); act, hop = vad(vo_stem); sf = round(float(act[: int(hw / hop)].mean()), 3); sf_max = round(P["speech_frac"] * T["speech_x"], 3)
        chk("speech_frac", sf, sf <= sf_max, f"<= {sf_max} (ref {P['speech_frac']} x{T['speech_x']})", "speech density measured by VAD on the rendered VO stem")
        gaps = [g for g in longest_gaps(act, hop) if g[0] < hw]; gap_max = round(P["longest_gap_s"] * T["gap_x"], 2); bad = []
        if nonvo and os.path.exists(nonvo):
            y, sr = load_mono(nonvo); db = frame_db(y, sr, 0.1); med = float(np.median(db[db > -80])) if np.any(db > -80) else -80
            for t, g in gaps:
                if g <= gap_max: continue
                seg = db[int(t / 0.1): int((t + g) / 0.1)]; carried = float(np.mean(seg > med - T["hole_lu"])) if len(seg) else 0.0
                if carried < 0.9: bad.append({"t": t, "gap": g, "carried_frac": round(carried, 2)})
            chk("dead_air", bad, not bad, f"gaps > {gap_max}s must be carried by the non-VO bus (>= 90% above median-{T['hole_lu']} dB)", "a hold is fine when sound carries it; silence over a hero shot is dead air")
        else: chk("dead_air", None, False, "measured", "no non-VO stem to measure carrying sound: unmeasurable = FAIL")
        words = words_from(vo_stem); starts = [w[1] for w in words if w[1] < hw]
        cow = round(sum(1 for c in cuts if any(abs(c - s) <= 0.12 for s in starts)) / len(cuts), 2) if cuts else 0.0
        chk("cut_on_word_rate", cow, cow >= T["cut_on_word_x"] * P["cut_on_word_rate"], f">= {T['cut_on_word_x'] * P['cut_on_word_rate']:.2f} (ref {P['cut_on_word_rate']})", "cuts land on WORD onsets (whisper on the VO stem), not on design hits the mix builder placed itself")
    else:
        for n in ("speech_frac", "dead_air", "cut_on_word_rate"): chk(n, None, False, "measured", "no VO stem: unmeasurable = FAIL")
    if a.ref_selftest:
        return finish(a, checks, shas, dur, P)
    # --- checks that need the spec / mix / manifest / lane ---
    for n in ("spec", "mix", "manifest", "lane"):
        if not getattr(a, n) or not os.path.exists(getattr(a, n)): print(f"watch_gate REFUSED: --{n} required"); return 2
    spec = json.load(open(a.spec)); mix = json.load(open(a.mix)); man = {s["id"]: s for s in json.load(open(a.manifest))["shots"]}; lane = json.load(open(a.lane))
    shas.update({"spec": sha(a.spec), "mix": sha(a.mix), "manifest": sha(a.manifest), "lane": sha(a.lane)}); segs = spec["segments"]
    if MR: shas["mix_report"] = sha(a.mix_report); shas["stems"] = {k: v["sha"] for k, v in MR.get("stems", {}).items()}
    # spec-level replay twin keyed on (src, window) OVERLAP — a later window of the same rolling take is a designed return, the same seconds are not
    seen = []; rep2 = []
    for sg in segs:
        key = sg["src"]; t0 = sg.get("t0", 0.0); slot = sg["t_out"] - sg["t_in"]; designed = man.get(sg.get("split_of", sg["shot"]), {}).get("reuse") == "insert" and slot <= 1.5
        ov = [s for s in seen if s[0] == key and not (t0 + slot <= s[1] or t0 >= s[2])]
        if ov and not designed: rep2.append(sg["shot"])
        seen.append((key, t0, t0 + slot))
    chk("replay_windows", rep2, not rep2, "== []", "segments re-showing the same seconds of a source (window overlap, not filename)", "spec")
    # line on speaker (ORB on-camera lines included; vo lines pass)
    vo = sorted(mix.get("vo", []), key=lambda v: v["t"]); off = []
    for v in vo:
        sg = next((s for s in segs if s["t_in"] <= v["t"] < s["t_out"]), None)
        if not sg: continue
        shot = man.get(sg.get("split_of", sg["shot"]), {}); spk = v.get("speaker") or v.get("line", "").split("_")[-1]
        if shot.get("reuse") == "insert" or sg.get("reaction_of"): continue
        on_cam = v.get("on_camera") is True or (spk != "ORB")
        if on_cam and spk not in shot.get("characters", []): off.append((v.get("line"), sg["shot"]))
    chk("line_off_speaker", len(off), len(off) == 0, "== 0", f"an on-camera line over a shot without that character: {off[:6]}", "spec")
    # speaker-change cut: a new speaker gets a cut within 0.15 s to a shot that holds them (CU/MCU/ECU/OTS/MS)
    prev = None; need = 0; got = 0; miss = []
    for v in vo:
        spk = v.get("speaker") or v.get("line", "").split("_")[-1]
        if prev is not None and spk != prev:
            need += 1; sg = next((s for s in segs if abs(s["t_in"] - v["t"]) <= 0.15), None); shot = man.get((sg or {}).get("split_of", (sg or {}).get("shot")), {})
            if sg and (spk in shot.get("characters", []) or sg.get("reaction_of")) and shot.get("shot_type") in ("CU", "MCU", "ECU", "OTS", "MS", "INS"): got += 1
            else: miss.append(v.get("line"))
        prev = spk
    rate = round(got / need, 2) if need else 1.0; chk("speaker_change_cut_rate", rate, rate >= 0.8, ">= 0.80 (ref 7/7)", f"speaker changes without a cut to that speaker: {miss[:6]}", "spec")
    # foley cover: rendered foley stem level per slot
    fs = stem("foley")
    if fs and os.path.exists(fs):
        y, sr = load_mono(fs); db = frame_db(y, sr, 0.1); vs = stem("vo"); vdb = frame_db(*load_mono(vs), 0.1) if vs and os.path.exists(vs) else None; cov = 0; weak = []
        for sg in segs:
            i0, i1 = int(sg["t_in"] / 0.1), max(int(sg["t_in"] / 0.1) + 1, int(sg["t_out"] / 0.1)); seg = db[i0:i1]
            if len(seg) == 0: continue
            active = float(np.mean(seg > -45)); ok = active >= 0.9
            if ok and vdb is not None:
                vseg = vdb[i0:i1]; both = (vseg > -45) & (seg > -45)
                if both.any() and float(np.mean((vseg - seg)[both])) > T["foley_under_vo_db"]: ok = False; weak.append(sg["shot"])
            cov += ok
        fc = round(cov / len(segs), 2); chk("foley_cover", fc, fc >= 0.9, f">= 0.90 (present >=90% of slot and within {T['foley_under_vo_db']} dB of VO)", f"foley measured on the rendered foley stem; too quiet under VO: {weak[:6]}")
    else: chk("foley_cover", None, False, "measured", "no foley stem in the mix report: unmeasurable = FAIL")
    # text: count, size, animation — render minus plate
    R = json.load(open(a.video.replace(".mp4", "_report.json"))) if os.path.exists(a.video.replace(".mp4", "_report.json")) else None
    texts = [o for s in (R or {}).get("segments", []) for o in s.get("abs_ops", []) if o["op"] in ("text", "text2") and o["appear"] < hw] if R else [dict(op=o["op"], appear=sg["t_in"] + o["t_on"] - o.get("lead", 0.3), t_off=sg["t_in"] + o.get("t_off", 0), text=o.get("text")) for sg in segs if sg["t_in"] < hw for o in sg.get("ops", []) if o.get("op") in ("text", "text2")]
    chk("text_count", len(texts), len(texts) >= 1, ">= 1 in the hook", "a hook without a single text pop is a Law 4 failure, not a vacuous pass", "spec")
    tb = P.get("text_bands", {"pops_per_45s": [4, 8], "on_screen_s": [0.5, 2.5]}); n45 = round(len(texts) * 45.0 / max(hw, 1), 1)
    chk("text_pops_per_45s", n45, tb["pops_per_45s"][0] <= n45 <= tb["pops_per_45s"][1], f"in {tb['pops_per_45s']} (reference ledger: 5 pops / 45 s)", "text is sparse and designed; a pop per claim reads as captions", "spec")
    longs = [round(o["t_off"] - o["appear"], 2) for o in texts if "t_off" in o and o["t_off"] is not None]
    chk("text_on_screen_s", longs, all(tb["on_screen_s"][0] <= x <= tb["on_screen_s"][1] for x in longs), f"each in {tb['on_screen_s']} s", "the reference's pops hold 0.6-2.2 s: long enough to read, gone before it becomes a caption", "spec")
    if a.plate and os.path.exists(a.plate) and texts:
        shas["plate"] = sha(a.plate); W, H = 1920, 1080; hs = []; anim = []
        for o in texts:
            def bbox_h(t):
                fa = frames(a.video, 24, 480, 270, t0=max(0, t), dur=1 / 24.0); fp = frames(a.plate, 24, 480, 270, t0=max(0, t), dur=1 / 24.0)
                if len(fa) == 0 or len(fp) == 0: return 0
                d = np.abs(fa[0].astype(int) - fp[0].astype(int)) > 40; rows = np.where(d.sum(axis=1) > 3)[0]
                return int((rows.max() - rows.min() + 1) * (H / 270)) if len(rows) else 0
            h1, h2 = bbox_h(o["appear"] + 0.10), bbox_h(o["appear"] + 0.40); hs.append(h2); anim.append(abs(h1 - h2) / max(h2, 1))
        floor = int(P["text_min_frac_h"] * H); chk("text_min_px", min(hs), min(hs) >= floor, f">= {floor} (ref {P['text_min_frac_h']} of frame height)", f"rendered text block height (render minus plate): {hs}")
        chk("text_animated", [round(x, 2) for x in anim], all(x >= 0.05 for x in anim), ">= 0.05 change in the first 0.3 s", "a pop must move; a static chip is not designed text")
    else:
        chk("text_min_px", None, False, "measured", "no --plate render: text size unmeasurable = FAIL"); chk("text_animated", None, False, "measured", "no --plate render: unmeasurable = FAIL")
    # cards: scene changes inside the card window on the render
    cards = [o for s in (R or {}).get("segments", []) for o in s.get("abs_ops", []) if o["op"] == "cards"] if R else []
    if cards:
        bad = []
        for c in cards:
            tr = [t for t in scene_times(a.video, 0.10, c["t0"], c["t1"] - c["t0"])]; pts = [0.0] + tr + [c["t1"] - c["t0"]]; sp = max(b2 - a2 for a2, b2 in zip(pts, pts[1:]))
            if len(tr) < c["n"] - 1 or sp > 0.6: bad.append({"t0": c["t0"], "changes": len(tr), "needed": c["n"] - 1, "max_spacing": round(sp, 2)})
        chk("card_cadence", bad, not bad, "each card <= 0.6 s, measured as scene changes", "an archive stack is a whoosh, not a slideshow")
    # music hole + hits + arc on the rendered buses
    nv = stem("nonvo"); sx = stem("sfx"); mr = stem("music_raw") or stem("music")
    if nv and os.path.exists(nv):
        y, sr = load_mono(nv); db = frame_db(y, sr, 0.1); med = float(np.median(db[db > -80])) if np.any(db > -80) else -80; low = db < med - T["hole_lu"]; hole = 0; run = 0
        for x in low[: int(dur / 0.1)]:
            run = run + 1 if x else 0
            if run >= 5: hole += 1
        chk("music_hole_s", round(hole * 0.1, 1), hole == 0, f"== 0 (non-VO bus < median-{T['hole_lu']} dB for >= 0.5 s)", "music out must be replaced by drone/sfx, not silence — measured on the rendered non-VO bus")
    else: chk("music_hole_s", None, False, "measured", "no non-VO stem: unmeasurable = FAIL")
    if texts:
        if sx and os.path.exists(sx):
            ons, y, sr = onsets(sx); pk = frame_db(y, sr, 0.05); hits = 0; miss = []
            for o in texts:
                near = [t for t in ons if abs(t - o["appear"]) <= 0.2 and pk[min(len(pk) - 1, int(t / 0.05))] > -30]
                if near: hits += 1
                else: miss.append(o.get("text"))
            chk("text_hits", f"{hits}/{len(texts)}", hits == len(texts), "== all (onset in the sfx stem within 0.2 s, > -30 dBFS)", f"text pops without a hit on the rendered sfx bus: {miss[:5]}")
        else: chk("text_hits", f"0/{len(texts)}", False, "== all", "no sfx stem in the mix report: the design bus never reached the mix (v3's failure) = FAIL")
    if mr and os.path.exists(mr):
        y, sr = load_mono(mr); db = frame_db(y, sr, 0.5); lv = db[db > -70]; levels = len(set(np.round(lv / 3.0))) if len(lv) else 0; rng = round(float(np.percentile(lv, 95) - np.percentile(lv, 5)), 1) if len(lv) else 0
        chk("music_arc", {"levels": int(levels), "range_db": rng}, levels >= 3 and rng >= 6, ">= 3 distinct levels and >= 6 dB range on the raw music stem", "the cue must move (sections/hits), measured pre-duck so VO ducking cannot fake it")
    else: chk("music_arc", None, False, "measured", "no music stem: unmeasurable = FAIL")
    # HOST PERFORMS (Law 2c): ORB has no mouth — its speech IS the halo. For every ORB line over a shot that holds ORB, the render's halo
    # luminance (brightest 1.5% of pixels per frame) must PULSE (std >= floor) and track the line's envelope (best-lag r >= floor).
    # Prototype 2026-09-09 on S001 x L01: std 4.70, r 0.54 at lag 0.50 s, shuffled null 0.02 -> floors 2.0 / 0.30.
    hb = P.get("halo_bands", {"std_min": 2.0, "corr_min": 0.30, "max_lag_s": 0.6}); halo_rows = []; halo_bad = []
    for v in vo:
        spk = v.get("speaker") or v.get("line", "").split("_")[-1]
        if spk != "ORB": continue
        sg = next((s_ for s_ in segs if s_["t_in"] <= v["t"] < s_["t_out"]), None); shot = man.get((sg or {}).get("split_of", (sg or {}).get("shot")), {})
        if not sg or "ORB" not in shot.get("characters", []) or shot.get("reuse") == "insert": continue
        try:
            import librosa
            t0w = max(0.0, v["t"] - 0.3); durw = float(v.get("dur", 1.0)) + 0.9; fr = frames(a.video, 24, 320, 180, t0=t0w, dur=durw).astype(np.float32)
            if fr.ndim < 3 or len(fr) < 12: continue
            halo = np.array([np.sort(f.flatten())[-int(320 * 180 * 0.015):].mean() for f in fr]); hz = (halo - halo.mean()) / (halo.std() + 1e-6)
            y, sr = librosa.load(v["file"], sr=16000); env = librosa.feature.rms(y=y, frame_length=1333, hop_length=667)[0]; env = env / (env.max() + 1e-9)
            best = -9.0
            for lag in range(0, max(1, min(len(hz) - len(env), int(hb["max_lag_s"] * 24) + 8))):
                seg = hz[lag:lag + len(env)]
                if len(seg) < len(env): break
                best = max(best, float(np.corrcoef(seg, env)[0, 1]))
            row = {"line": v.get("line"), "shot": sg["shot"], "halo_std": round(float(halo.std()), 2), "corr": round(best, 2)}; halo_rows.append(row)
            if row["halo_std"] < hb["std_min"] or row["corr"] < hb["corr_min"]: halo_bad.append(row)
        except Exception as e: halo_bad.append({"line": v.get("line"), "error": str(e)[:60]})
    if halo_rows or halo_bad: chk("host_halo", halo_rows, not halo_bad, f"halo std >= {hb['std_min']} and best-lag r >= {hb['corr_min']} on every ORB on-camera line", f"the host must visibly perform its line (halo pulse tracks the voice); failing: {halo_bad[:4]}")
    # camera language (Law 4/6): per-KIND counts of the ops the assembler actually drew (render report), floors = 0.8 x the reference ledger
    kinds = {"punch_in": 0, "punch_out": 0, "flash_cut": 0, "whip": 0, "wipe": 0, "glow_key": 0, "eased": 0}
    for sgr in (R or {}).get("segments", []):
        if sgr.get("t_in", 0) >= hw: continue
        for o in sgr.get("abs_ops", []):
            if o["op"] == "punch": kinds["punch_in" if o.get("z1", 1) > o.get("z0", 1) else "punch_out"] += 1; kinds["eased"] += (o.get("ease", "linear") != "linear")
            elif o["op"] == "snap_out": kinds["punch_out"] += 1
            elif o["op"] in ("whiteout", "flash"): kinds["flash_cut"] += 1
            elif o["op"] == "whip": kinds["whip"] += 1
            elif o["op"] == "fg_wipe": kinds["wipe"] += 1
            elif o["op"] == "glow_key": kinds["glow_key"] += 1
    cb = P.get("camera_bands", {"punch_in": 8, "punch_out": 6, "flash_cut": 2, "whip": 1, "wipe": 1, "glow_key": 1})
    short = {k: (kinds.get(k, 0), v) for k, v in cb.items() if kinds.get(k, 0) < v}
    chk("camera_kinds", kinds, not short and (kinds["punch_in"] == 0 or kinds["eased"] >= 0.8 * kinds["punch_in"]), f"floors {cb} (0.8 x ledger: zoom_in 10, zoom_out 8, flashes 3, whip 2, wipe 2, glow 1) and >= 80% of punches eased", f"the reference's camera grammar per kind, not a total op count; short: {short}", "report")
    # action on the word (Law 4): a subject-motion event on the render within 0.25 s of each emphasis-word onset the builder placed
    aw = [o for sgr in (R or {}).get("segments", []) for o in [sgr.get("action_on_word")] if o] if R else []
    placed = [x for sg in segs for x in [sg.get("action_on_word")] if x]
    if placed:
        try:
            sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import clip_bank as CB; hit = 0; miss = []
            for sg in segs:
                x = sg.get("action_on_word")
                if not x: continue
                chars = man.get(sg.get("split_of", sg["shot"]), {}).get("characters", [])
                _, ev, peaks, cover = CB.subject_motion(a.video, chars) if False else (None, None, None, None)
                # measure the RENDER around the word: subject motion on a 1.5 s window centred on the word onset
                t0w = max(0.0, x["word_t"] - 0.75); tmp = os.path.join(os.path.dirname(a.video), f"_aow_{sg['shot']}.mp4")
                subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", f"{t0w:.3f}", "-t", "1.5", "-i", a.video, "-an", "-c:v", "libx264", "-preset", "ultrafast", "-crf", "20", tmp])
                sm, ev, pk, cov = CB.subject_motion(tmp, chars); os.remove(tmp)
                if any(abs((t0w + p_) - x["word_t"]) <= 0.25 for p_ in pk): hit += 1
                else: miss.append((x["word"], sg["shot"]))
            rate = round(hit / len(placed), 2); chk("action_on_word_rate", rate, rate >= 0.8, ">= 0.80 of placed actions land within 0.25 s (render-measured subject motion)", f"the clip's action lands ON the word; missed: {miss[:5]}")
        except Exception as e: chk("action_on_word_rate", None, False, "measured", f"measurement failed: {e}")
    else: chk("action_on_word_placed", 0, False, ">= 1 emphasis word with the action landed on it (builder --ledger)", "no action-on-word placements in the spec: the reference lands 5 explicit actions on words in 45 s", "spec")
    # look
    per = look_stats(a.video, segs, man); outl = mad_outliers(per, T["look_k"]); ceil = max(1, len(per) // 10)
    chk("look_outliers", outl, len(outl) <= ceil, f"<= {ceil} (MAD k={T['look_k']}, look_event segments excluded)", "segments far from their own set's look, designed events excluded")
    return finish(a, checks, shas, dur, P, lane)
def strips(video, outdir, dur, fps=4):
    os.makedirs(outdir, exist_ok=True); paths = []
    for s in range(0, int(dur) + 1, 33):
        p = os.path.join(outdir, f"strip_{s:03d}s.jpg"); subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", str(s), "-t", "33", "-i", video, "-vf", f"fps={fps},scale=200:-1,tile=8x17", "-frames:v", "1", "-q:v", "4", p]); paths.append(p)
    return paths
def finish(a, checks, shas, dur, P, lane=None):
    out = os.path.splitext(a.json or a.video)[0]; paths = strips(a.video, out + "_strips", dur); verdict = "PASS" if all(c["verdict"] == "PASS" or (c["verdict"] == "N/A" and P.get("voice") == "none") for c in checks) else "FAIL"
    rep = {"video": a.video, "duration": dur, "verdict": verdict, "profile": a.profile, "sha256": dict(shas, strips={os.path.basename(p): sha(p) for p in paths}), "checks": checks, "strips": paths, "promise_proof": (lane or {}).get("promise", {}).get("proof_shots"),
           "rule": "deliver.py recomputes every sha above; WATCH_NOTES must name each strip's sha8 and agree with these numbers; a listen record is REQUIRED"}
    json.dump(rep, open(a.json or out + "_watch.json", "w"), indent=1)
    for c in checks: print(f"  {c['verdict']} {c['check']} [{c['level']}]: {str(c['value'])[:70]} ({c['threshold']}) — {c['why'][:80]}")
    print(f"watch_gate v2: {verdict} ({sum(c['verdict']=='FAIL' for c in checks)} FAIL / {len(checks)})  strips: {len(paths)} -> look at them; notes must cite their sha8")
    return 0 if verdict == "PASS" else 1
if __name__ == "__main__": sys.exit(main())
