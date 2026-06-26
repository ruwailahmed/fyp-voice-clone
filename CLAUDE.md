# CLAUDE.md — project brief for Claude Code

Read this first. It tells you what this project is, how it runs, and the traps to avoid.

## What this is

**Rhapsody** — a Final Year Project: a **one-shot voice cloning** web app with **emotion &
prosody control**. Record ~10s of a voice → type text → pick an emotion → it speaks the
text in that voice. Built on the **pretrained VoxCPM2** model (OpenBMB). **No model was
trained** — the project is the *system*: the control layer, the web UI, the GPU deployment,
and the evaluation.

## Architecture — two independent pieces

1. **Backend** (`backend/voxcpm_server.py`): a FastAPI server that loads VoxCPM2 and exposes
   `POST /clone` + `GET /health`. **It runs on a free Google Colab T4 GPU**, not locally —
   VoxCPM2 needs CUDA + Python 3.10–3.12. The notebook `fyp_colab.ipynb` installs deps,
   writes the server, launches it, and exposes it publicly with a **cloudflared** tunnel.
2. **Frontend** (`frontend/index.html`): one self-contained static HTML file (vanilla JS,
   no build, no dependencies). It calls the backend's tunnel URL. The user pastes that URL
   into the in-app **⚙ settings** panel (saved in `localStorage`).

They talk over plain HTTPS multipart. CORS is open on the server.

## How to run it (the only correct way)

1. Open `fyp_colab.ipynb` in Colab → **Runtime ▸ Change runtime type ▸ T4 GPU** → **Run all**.
2. Wait ~5 min. The last cell prints `PUBLIC_API_URL = https://<random>.trycloudflare.com`.
3. Open `frontend/index.html` in a browser, open **⚙**, paste that URL, **Connect**.
   The status pill must read **`live · cuda`** (that's VoxCPM on GPU).
4. Record/upload a reference, type text, choose emotion, **Clone & speak**.

Full guide: `docs/HOW_TO_RUN.md`. Demo-day script: `docs/DEMO_RUNBOOK.md`.

## The /clone contract

`POST {url}/clone` (multipart form):
- `text` (str), `emotion` (one of the 9 below), `speed` (float ~0.5–2), `cfg` (float,
  default 3.0), `steps` (int, default 10), `reference` (audio file).
- Returns a 48 kHz WAV.

Emotions: `default friendly cheerful excited sad angry terrified shouting whispering`.
The frontend maps each to a **strong style prompt** prepended to the text (see `EMO_PROMPT`
in `index.html`) and sends `emotion=default`, so the prompt drives everything client-side.

## Gotchas (these have all bitten — heed them)

- **Free Colab = one GPU at a time + idle disconnects.** If you re-run the notebook while an
  old runtime is alive, the new one gets stuck "Connecting" (no second GPU). Terminate old
  sessions (Runtime ▸ Manage sessions) or use another Google account.
- **The tunnel URL changes every run.** Nothing should hardcode it. Re-paste in ⚙.
- **"Sounds robotic" = wrong backend.** There is NO local backend anymore. If the pill says
  `cpu` or you hear a robotic voice, the frontend is pointed at the wrong/old URL — re-paste
  the real `…trycloudflare.com` URL (pill must say `cuda`).
- **Emotion not "sticking"?** Two causes: (a) the reference is too *expressive* (it overrides
  the prompt — record neutral), or (b) `cfg` too low (raise it, the server accepts a `cfg`
  param; the frontend can send a higher value). Judge by **ear**, not clip duration.
- **Fidelity:** reference must be clean (quiet room), ~10–15s, fairly neutral. The frontend
  already downsamples to 16 kHz mono + normalizes (`prepareRef`).
- **Never commit** `.venv*/`, `OpenVoice/`, `checkpoints/`, `*.pth`, `.chrome-profile/`,
  `.api_url.txt` — see `.gitignore`. The repo is code + docs only.

## Editing notes

- To change the backend, edit `backend/voxcpm_server.py`, then regenerate the notebook:
  `python tools/build_voxcpm_notebook.py` (writes `fyp_colab.ipynb`), commit, and re-run in
  Colab. The notebook embeds the server via `%%writefile`.
- The frontend is the single file `frontend/index.html` — HTML + CSS + JS inline.
- `tools/cdp_drive.py` is Ruwail's Mac-specific browser automation for driving Colab
  headlessly; **the partner does not need it** — just run the notebook manually.

## FYP framing (for the report / viva — keep it honest)

Present it as a **voice-cloning system built on a pretrained backbone**, not a trained model.
Higgs Audio (the original proposal) and OpenVoice were evaluated as **baselines**; VoxCPM2
was selected on fidelity + control. Honest answer to "did you train it?": *"No — training a
foundation model was out of scope on our compute; we built the one-shot control system,
interface, and evaluation."* That survives every question.
