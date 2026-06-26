# How to run Rhapsody

Two pieces: the **backend** (VoxCPM2 on a free Colab GPU) and the **frontend** (a static
HTML file in your browser). ~10 minutes start to finish.

---

## Part A — Backend (Google Colab, free GPU)

1. Open the notebook in Colab — either:
   - one-click: <https://colab.research.google.com/github/ruwailahmed/fyp-voice-clone/blob/main/fyp_colab.ipynb>
   - or upload `fyp_colab.ipynb` to <https://colab.research.google.com>.
2. **Runtime ▸ Change runtime type ▸ T4 GPU ▸ Save.** (Required — VoxCPM needs a GPU.)
3. **Runtime ▸ Run all.** Click **"Run anyway"** on the "not authored by Google" warning.
4. Wait ~5 min (it downloads the 2B model on first run). When you see:
   ```
   ============================================================
     PUBLIC_API_URL = https://something.trycloudflare.com
   ============================================================
   [init] ready. sample_rate = 48000
   ```
   **copy that URL.** Leave the Colab tab open — the last cell stays running on purpose to
   keep the runtime alive.

> If a cell errors with "no GPU" → you skipped step 2. If the runtime is stuck "Connecting"
> → you already have another Colab GPU session open; close it (Runtime ▸ Manage sessions).

## Part B — Frontend (your browser)

1. Double-click **`frontend/index.html`**.
2. Click the **⚙** button (bottom-right) → paste the `https://….trycloudflare.com` URL →
   **Connect**.
3. The status pill (top-right) turns green and reads **`live · cuda`**. ✅

## Part C — Clone a voice

1. **Reference:** click the mic orb and record **10–15s** (quiet room, speak naturally),
   or upload a clean `.wav`/`.mp3`. Wait for **"✓ Reference ready"**.
2. Type the **text**, pick an **emotion**, optionally set **speed**.
3. **Clone & speak.** First clone of a new voice takes ~15–30s; then it's faster.

**For best results:** record the reference *clean and fairly neutral*. A very expressive
reference will override the emotion control; judge emotion changes by ear.

---

## Pre-render the offline demo set (recommended for presentations)

So a Colab disconnect can't ruin a live demo, bake your demo clips locally:

```bash
# with the backend running and its URL in .api_url.txt:
echo "https://YOUR-url.trycloudflare.com" > .api_url.txt
bash tools/render_samples.sh /path/to/your_reference.wav
```

This fills `frontend/samples/` with one clip per emotion. In the app, flip **Rehearsal
mode** (⚙) to play those with no backend needed.

## Troubleshooting

| Symptom | Fix |
|---|---|
| Pill says `cpu` / voice sounds robotic | Wrong/old URL. Re-paste the real `trycloudflare.com` URL — pill must say `cuda`. |
| "Failed to fetch" | Backend/tunnel died (Colab disconnected). Re-run the notebook, paste the **new** URL. |
| Runtime stuck "Connecting" | Another Colab GPU session is open. Runtime ▸ Manage sessions ▸ terminate it. |
| Emotion doesn't change much | Reference too expressive (record neutral), or raise `cfg`. |
| Clone doesn't sound like the person | Reference too short/noisy. Re-record 10–15s, clean, quiet room. |
