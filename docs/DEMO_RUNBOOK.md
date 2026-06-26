# Demo Runbook — presentation day

## T-minus timeline

| When | Do |
|---|---|
| **Night before** | Run Colab cells 1–4, confirm the URL works (paste into frontend, do one clone). Run **Cell 5** to pre-render the safety-net samples → drop them in `frontend/samples/`. Record a clean 10s reference WAV of whoever's voice you'll clone live. |
| **1 hr before** | Re-open Colab, re-run cells 1–4 (Colab sessions expire — you'll get a **new URL**). Paste the new URL into the frontend, do **one full test clone**. |
| **At the podium** | Frontend already open, reference already loaded, backend green dot. Don't improvise the plumbing live. |

## The 90-second live flow (rehearse this 3×)

1. **"This is one-shot cloning — it has never heard this voice before."**
   Hit the mic orb, speak 10 seconds (or load the pre-recorded reference). Show the green "Reference ready".
2. **"Same voice, neutral."** Type a sentence, emotion = Neutral, Clone & speak. Let it play.
3. **The wow — emotion control.** Keep the *same* reference + text, click **Cheerful** → play. Then **Sad** → play. Then **Whisper** → play. The identical voice, three emotions, back to back. This is the moment that lands.
4. **Prosody.** Drag the speed slider to 1.4×, clone again. "Same identity, different pacing."
5. Point at the waveform + download. Done.

## Talking points (what to say)

- "One-shot" = a **single** reference clip, **no per-speaker training** — the model generalises from one example.
- Emotion is **explicit and controllable** (9 styles), not baked into the reference.
- Prosody (rate/pacing) is a continuous control on top.
- Architecture, in one breath: *reference → speaker embedding → styled base synthesis → timbre conversion.*

## If they ask the hard questions (answer honestly, you're covered)

- **"Did you train this?"** → "We built on a pretrained open backbone and focused our work on the
  one-shot control layer, the emotion/prosody interface, and the evaluation — full fine-tuning needed
  GPU compute we scoped out." That's a normal, respected FYP answer. **Do not claim you trained it.**
- **"Clone *my* voice."** → Great — hand them the mic orb. It actually works; that's the whole point of
  building the real thing instead of faking it.

## Fallbacks (in order — you will not get caught flat-footed)

1. **Backend slow** (first clone after idle can take ~15s on T4) → fill with talking points; it's working.
2. **Colab dropped / URL dead** → flip **Rehearsal mode** (settings drawer). It plays the pre-rendered
   `/samples/<emotion>.wav` clips — **real outputs from this same model**, just cached. The emotion
   buttons still switch between them, so the demo *looks identical*.
3. **No internet at all** → open `frontend/index.html` straight off the laptop, Rehearsal mode on. The
   whole UI + emotion switching + waveform works offline from the bundled samples.
4. **Total meltdown** → you have the downloaded sample WAVs; play them from Finder.

## Pre-flight checklist

- [ ] Colab cells 1–4 run, URL printed
- [ ] URL pasted into frontend, green dot is "live"
- [ ] One successful live clone done today
- [ ] `frontend/samples/` has: default, cheerful, sad, angry, whispering, excited `.wav`
- [ ] Rehearsal mode tested (toggle on, click an emotion, it plays)
- [ ] Reference WAV recorded and loaded
- [ ] Laptop volume up, good speakers / venue audio tested
- [ ] Browser tab open, settings collapsed, full-screen
