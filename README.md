# Rhapsody — One-Shot Voice Cloning with Emotion & Prosody Control

Final Year Project. A **working** one-shot voice cloner: record ~10 seconds of any voice,
type text, choose an emotion, and hear it spoken back in that voice — with controllable
emotion and pacing. Built on the pretrained **VoxCPM2** model (OpenBMB), wrapped in a
custom control layer, web UI, and a free-GPU deployment.

> **What's ours vs. the model:** we did **not** train a model. The contribution is the
> one-shot cloning *system* — the emotion/prosody control interface, the web app, the
> GPU-deployment architecture, and the evaluation — on top of a pretrained backbone.
> (See `CLAUDE.md` for the honest framing to use in the report/viva.)

## Architecture (two pieces)

```
┌─────────────────────────┐         cloudflared            ┌──────────────────────────┐
│  frontend/index.html    │  ── HTTPS /clone, /health ──>  │  VoxCPM2 on a free Colab │
│  (static web app, runs  │   <── 48 kHz cloned WAV ──     │  T4 GPU (fastapi server) │
│   in any browser)       │                                │  fyp_colab.ipynb         │
└─────────────────────────┘                                └──────────────────────────┘
```

- **Backend** = `backend/voxcpm_server.py`, run inside **`fyp_colab.ipynb`** on a free
  Colab GPU and exposed via a `cloudflared` quick-tunnel. (VoxCPM2 needs CUDA + Python
  3.10–3.12, which Colab has and most laptops don't — that's why it lives on Colab.)
- **Frontend** = one self-contained `frontend/index.html`. No build step. You paste the
  Colab tunnel URL into its ⚙ settings panel.

## Quick start

**→ Full step-by-step is in [`docs/HOW_TO_RUN.md`](docs/HOW_TO_RUN.md). The short version:**

1. **Start the backend:** open `fyp_colab.ipynb` in Google Colab
   ([one-click link](https://colab.research.google.com/github/ruwailahmed/fyp-voice-clone/blob/main/fyp_colab.ipynb)),
   set runtime to **T4 GPU**, **Runtime ▸ Run all**. After ~5 min it prints a
   `PUBLIC_API_URL = https://….trycloudflare.com`. Copy it.
2. **Start the frontend:** double-click `frontend/index.html`. Open the **⚙** panel
   (bottom-right), paste the URL, hit **Connect** → dot turns green (`live · cuda`).
3. **Clone:** record/upload ~10s of a voice → type text → pick an emotion → **Clone & speak**.

## Repo layout

```
frontend/index.html        the web app (record → emotion → prosody → clone)
backend/voxcpm_server.py    the VoxCPM2 FastAPI server (runs in Colab)
fyp_colab.ipynb            the Colab notebook that installs + runs the backend
tools/build_voxcpm_notebook.py   regenerates fyp_colab.ipynb from the server code
tools/render_samples.sh    pre-render the offline demo set from your voice
docs/HOW_TO_RUN.md         detailed run guide
docs/DEMO_RUNBOOK.md       presentation-day run-of-show + fallbacks
CLAUDE.md                  project brief for Claude Code (read this first if you use Claude)
```

## Key facts / gotchas

- **Free Colab is session-based:** it gives you **one GPU at a time** and disconnects on
  idle / after quotas. The tunnel URL **changes every run** — re-paste it in ⚙. For a
  live demo, pre-render samples (`tools/render_samples.sh`) so you don't depend on it.
- **Emotion control** = natural-language style prompts (`"(furious, shouting) ..."`). The
  `cfg` parameter controls how strongly emotion overrides the reference (default 3.0).
- **Fidelity tip:** record the reference **clean and fairly neutral** in a quiet room. An
  expressive reference fights the emotion prompt; a noisy one hurts the clone.
- **Backbone:** VoxCPM2 — OpenBMB, arXiv:2509.24650 (ICLR 2026).
