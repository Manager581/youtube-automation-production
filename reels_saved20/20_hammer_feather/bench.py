import sys, os, time; HERE = os.path.dirname(os.path.abspath(__file__)); src = open(HERE+"/scene.py").read().replace("render(OUT, JOBS)", "").replace("os.path.abspath(__file__)", repr(HERE+"/scene.py")); exec(compile(src, "scene", "exec"))
def go(tag, f=118):
    sc.camera = next(c for a, b, c in CAMS if a <= f < b); sc.frame_set(f); sc.render.filepath = f"{HERE}/bench/{tag}.png"; t = time.time(); bpy.ops.render.render(write_still=True); print(f"BENCH {tag} {time.time()-t:.2f}s", flush=True)
E = sc.eevee; E.taa_render_samples = 24; go("warm"); go("s24"); E.taa_render_samples = 12; go("s12"); E.use_raytracing = False; go("s12_noRT"); E.use_raytracing = True; sc.render.use_motion_blur = False; go("s12_noblur"); sc.render.use_motion_blur = True; sc.render.motion_blur_shutter = .5
print("BENCH blur steps", E.motion_blur_steps, "shadow rays", E.shadow_ray_count, "steps", E.shadow_step_count, "rt scale", E.ray_tracing_options.resolution_scale); go("s12_hook", 60)
