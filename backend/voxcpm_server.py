"""
Rhapsody backend — VoxCPM2 one-shot voice cloning API.

This is the canonical server. It runs INSIDE a free Colab GPU notebook (see
`fyp_colab.ipynb`, which writes this file via %%writefile) and is exposed to the
internet with a cloudflared quick-tunnel. The static frontend (frontend/index.html)
calls it.

Contract:
    GET  /health            -> {status, device, model, emotions}
    POST /clone (multipart) -> audio/wav (48 kHz)
        text(str), emotion(str), speed(float), cfg(float), steps(int), reference(file)

Emotion is delivered as a natural-language style prefix prepended to the text, e.g.
"(furious, shouting angrily) ...". cfg_value controls how hard the model follows that
prompt vs. copying the reference's own prosody (higher = stronger emotion, lower fidelity).

Run locally only if you have an NVIDIA GPU + CUDA 12 + Python 3.10–3.12:
    pip install voxcpm fastapi "uvicorn[standard]" python-multipart soundfile
    uvicorn voxcpm_server:app --host 0.0.0.0 --port 8000
"""
import os
import soundfile as sf
from fastapi import FastAPI, File, UploadFile, Form, HTTPException
from fastapi.responses import FileResponse
from fastapi.middleware.cors import CORSMiddleware
from voxcpm import VoxCPM

# emotion preset -> VoxCPM style prefix (read as a control instruction, not spoken)
EMOTION_STYLE = {
    "default": "",
    "friendly": "(warm, friendly, welcoming and kind tone)",
    "cheerful": "(extremely cheerful, upbeat, joyful and smiling)",
    "excited": "(extremely excited, energetic, fast tone)",
    "sad": "(deeply sad, sorrowful, slow and trembling, on the verge of tears)",
    "angry": "(furious, shouting angrily with intense rage)",
    "terrified": "(terrified, fearful, trembling)",
    "shouting": "(shouting very loudly and forcefully)",
    "whispering": "(very soft quiet whisper, hushed and breathy)",
}
EMOTIONS = list(EMOTION_STYLE)

print("[init] loading VoxCPM2 (first run downloads the model, ~3-6 min) ...")
model = VoxCPM.from_pretrained("openbmb/VoxCPM2", load_denoiser=False)
SR = model.tts_model.sample_rate
print("[init] ready. sample_rate =", SR)

app = FastAPI(title="Rhapsody — VoxCPM One-Shot Clone API")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])


@app.get("/health")
def health():
    return {"status": "ok", "device": "cuda", "model": "VoxCPM2", "emotions": EMOTIONS}


@app.post("/clone")
async def clone(text: str = Form(...), emotion: str = Form("default"),
                speed: float = Form(1.0), cfg: float = Form(3.0), steps: int = Form(10),
                reference: UploadFile = File(...)):
    if emotion not in EMOTION_STYLE:
        raise HTTPException(400, f"emotion must be one of {EMOTIONS}")
    if not text.strip():
        raise HTTPException(400, "text is empty")
    suffix = os.path.splitext(reference.filename or "ref.wav")[1] or ".wav"
    ref = f"/content/ref_input{suffix}"
    with open(ref, "wb") as f:
        f.write(await reference.read())
    pace = "" if 0.9 <= speed <= 1.1 else ("(slower) " if speed < 0.9 else "(faster) ")
    style = EMOTION_STYLE[emotion]
    prompt = (style + " " + pace + text) if (style or pace) else text
    # cfg_value = how hard the model follows the style prompt vs the reference's own prosody
    wav = model.generate(text=prompt, reference_wav_path=ref,
                         cfg_value=float(cfg), inference_timesteps=int(steps))
    out = "/content/cloned.wav"
    sf.write(out, wav, SR)
    return FileResponse(out, media_type="audio/wav", filename="cloned.wav")
