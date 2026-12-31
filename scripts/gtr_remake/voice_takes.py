"""voice_takes.py : the energetic spoken lines that sound.py chops into wordless syllables. Local voice engine (Chatterbox, MIT licence, runs on this Mac, nothing is uploaded),
speaking with the project's own voice sample. Writes assets/gtr_remake/voice/{a..g}.wav (git-ignored).
Run with the engine's own Python:  HF_HUB_OFFLINE=1 ~/tts-lab/mlx/venv/bin/python scripts/gtr_remake/voice_takes.py
The engine never says a line twice the same way, and sound_recipe.json points at moments inside exactly these takes. So existing takes are left alone;
after new ones the syllables have to be picked again ("voice" in the recipe: take, start, length, depth)."""
import glob, os, shutil, tempfile, warnings; warnings.filterwarnings("ignore")
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../"); OUT = R + "assets/gtr_remake/voice/"
LINES = dict(a="Are you ready? Here we go! Rolling out tonight, brother!", b="Yeah! Uh! Come on now! Let's go! Oh yeah!", c="Ha ha ha! Hey! Woah! Huh!", d="Roll it up, hold it down, move it all around! Yeah, low and slow, here we go!", e="Never gonna slow it down! Run the whole town! Huh! Back it up, let it go!", f="Oh no, no, no! Whoa now, hold on! Go, go, go!", g="Who that? Right there! Hah! Rough ride, all night, hold tight, brother!")
if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True); todo = [k for k in LINES if not os.path.exists(OUT + k + ".wav")]; print("already there:", [k for k in LINES if k not in todo])
    if todo:
        from mlx_audio.tts.generate import generate_audio
        from mlx_audio.tts.utils import load_model
        m = load_model(model_path="mlx-community/Chatterbox-TTS-fp16")
        for k in todo:
            wild = k in "defg"
            with tempfile.TemporaryDirectory() as td: generate_audio(text=LINES[k], model=m, ref_audio=R + "assets/voice/voice_energized_ref.wav", output_path=td, file_prefix="s", join_audio=True, verbose=False, temperature=.85 if wild else .8, exaggeration=.9 if wild else .8); shutil.copy(sorted(glob.glob(td + "/*.wav"))[0], OUT + k + ".wav"); print(k, "ok", flush=True)
