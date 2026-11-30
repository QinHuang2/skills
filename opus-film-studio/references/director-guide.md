# Director's Guide (`DIRECTOR.md`)

A visually pretty single frame is only a postcard—not a film. Read this guide before writing `film.json` storyboards or scene transitions so your code directs attention, emotion, and rhythm like a human filmmaker.

---

## 1. Five-Beat Short Film Arc (30s – 60s)

Structure every narrative short around five distinct emotional beats rather than a flat list of facts:

1. **Beat 1 — Cold Visual Image (`0% – 15%`)**: Open on an evocative concrete detail before explaining anything (a single raindrop hitting hot volcanic soil, a blinking green cursor in 1979, a spinning compass needle).
2. **Beat 2 — Context & Stakes (`15% – 38%`)**: Pull back to a Wide Shot (`WS`) establishing scale, geography, or tension. Introduce the central question.
3. **Beat 3 — Mechanism / Craft (`38% – 68%`)**: Move into Medium (`MS`) and Extreme Close-Up (`ECU`) shots showing transformation, process, or conflict in motion.
4. **Beat 4 — Turning Point / Climax (`68% – 86%`)**: Peak visual movement and musical harmonic swell; deliver the core insight or emotional payoff.
5. **Beat 5 — Quiet Resonance (`86% – 100%`)**: Drop musical density back to solo instrument/pad; hold a calm framing (`>= 2.0s` tail hold) so the final thought lingers.

---

## 2. Shot-Scale Alternation Grammar

Tag every scene in `film.json` with `shotScale` (`WS`, `MS`, `CU`, `ECU`, or `OVERHEAD`) and never repeat the exact same scale back-to-back without a camera shift:

- **`WS` (Wide / Establishing)**: Horizon, landscape, full architecture, or macro map. Slow camera drift (`pan` or `0.97x -> 1.02x` push).
- **`MS` (Medium / Action)**: Primary subject occupying `35%–55%` of frame with environmental context.
- **`CU` / `ECU` (Close-Up / Tactile Detail)**: Pen nib touching wet paper, coffee crema swirl, oscilloscope waveform peak, radar blip. Fast micro-motion + shallow vignette focus.
- **`OVERHEAD` (Knolling / Cartography)**: Top-down 90° flat-lay table, blueprint desk, or satellite terrain sweep.

---

## 3. Cinematic Audio-Visual Editing (J-Cuts, L-Cuts & Breathing Room)

Avoid robotic "Slide 1 speaks -> stops -> cut -> Slide 2 speaks":

- **Pre-Line Breath (`leadInSec: 0.25–0.45s`)**: Let a new visual scene breathe for `300ms` before the narrator's voice enters, OR use a **J-Cut** (`jCutSec: 0.25s`) where the narrator's next sentence begins `0.25s` *before* the visual cut into the new scene, pulling the viewer across the edit seamlessly.
- **Post-Line Resonance (`tailSec: 0.40–0.85s`)**: Leave intentional acoustic space after weighty lines so the musical pluck or ambient texture answers the spoken phrase.
- **Visual Restraint During Dense Narration**: When a line carries complex numbers or names, calm the camera down so the viewer isn't fighting frantic motion while listening.

---

## 4. Director's Pre-Render Self-Check

Before final rendering, verify:

1. **Silhouette Readability**: If converted to grayscale at `320px` width, can you immediately tell where the eye is supposed to look in every scene?
2. **Color Progression**: Does palette temperature evolve across the 5 beats (e.g., cool dawn slate -> warm amber roast -> calm twilight)?
3. **Typography Restraint**: On-screen title cards and annotations complement narration (dates, coordinates, chapter titles, key figures)—never duplicate the full spoken transcript verbatim in center-screen text!
4. **Ending Hold**: Does the final shot hold cleanly for at least `1.8s` after the last spoken syllable fades out?
