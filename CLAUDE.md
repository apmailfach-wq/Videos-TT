# Videos-TT – Projektregeln für Claude

**Vollständige Format-Bibel: `GENERALDATEI.md` – vor jedem neuen Sketch lesen und befolgen.**
Neuer Sketch starten: `bash tools/new_sketch.sh <name> <ausgabe.mp4>`.
**Familien-Serie (Oma, Tante, Kevin): Stand, Figuren, Stimmen und Baukasten in `FAMILIEN-SERIE.md`.**

Ziel: deutsche Cartoon-Sketche für TikTok, die viral gehen.
Mit dem Nutzer auf Russisch (oder Deutsch, wenn er Deutsch schreibt) sprechen.

## Arbeitsweise
- **FREIGABE-PFLICHT:** Vor jedem neuen Video UND vor jeder Änderung an einem Video zuerst das
  Szenario bzw. den Änderungsplan schicken (Szenen, Dialoge, Gags, was sich ändert) und den Nutzer
  ausdrücklich fragen: „Darf ich so umsetzen – Ja oder Nein?“ Erst nach einem „Ja“ Stimmen erzeugen,
  animieren oder rendern. Nie eigenmächtig alles neu machen.
- Erst die Idee auf Viralität prüfen (in 1 Sekunde verständlich, funktioniert ohne Ton,
  alltäglicher deutscher Schmerz), dann animieren. Schwache Konzepte nicht still polieren.
- Kein Geld für neue Tools ausgeben, solange Claude + ElevenLabs nicht ausgereizt sind.
- ElevenLabs-Generierungen kosten Credits: nie zum "Retry" wiederholen.

## Drei Begriffe – immer auseinanderhalten
- **9:16** – nur das Format der Datei (1080 × 1920).
- **Safe Zone** – der Bereich, in dem alles Wichtige liegen muss.
- **Camera Framing** – wie nah die Kamera an Figuren/Objekte geht.

Ein formal korrektes 9:16-Video reicht NICHT: Es darf nichts Wichtiges am Rand
abgeschnitten oder unter der TikTok-Oberfläche versteckt sein.

## STRICT TIKTOK VIDEO FORMATTING RULES – MUST FOLLOW (für jedes Video)

Create the video specifically for TikTok, not just in a generic vertical format.

1. Video dimensions
   - Vertical 9:16 aspect ratio, 1080 × 1920 pixels.
   - Full-screen composition, edge-to-edge.
   - No black bars, no horizontal footage inside a vertical frame.

2. Safe zones – extremely important
   - Keep all important characters, faces, objects, text and visual information inside the central safe area.
   - Leave ~12% space at the top and ~20% at the bottom for TikTok interface elements.
   - Leave ~10% space on both the left and right sides.
   - Never place important content close to the frame edges.
   - Nothing important may be cut off by cropping.

3. Camera framing and zoom
   - Medium shots and wide shots are the default.
   - Avoid excessive close-ups and extreme zooms.
   - Never zoom in so much that other important characters or objects disappear from the frame.
   - Important detail: a short, controlled close-up, then return to the original composition.
   - Keep the scene visually balanced and easy to understand on a smartphone screen.
   - **Close-ups are NOT automatic.** A close-up is a deliberate artistic device for a punchline
     or a key detail, never constant camera switching.

4. Character and scene positioning
   - Keep characters fully visible whenever possible.
   - Do not cut off heads, hands, feet or important objects.
   - When characters interact, viewers must see their reactions and body language.
   - Consistent character sizes and proportions between shots.

5. Editing and visual clarity
   - Clean, professional transitions.
   - No unnecessary camera movements, sudden zooms or excessive visual effects.
   - Every scene must be immediately understandable on a small mobile screen.
   - Subtitles and important text inside the central safe area.
   - Do not overcrowd the frame.

6. FINAL QUALITY CONTROL – before delivering, check every single scene:
   - Is the composition correctly framed for TikTok?
   - Are any characters or objects accidentally cropped?
   - Are subtitles readable?
   - Is anything hidden behind TikTok interface elements?
   - Are close-ups necessary and properly controlled?
   If something is outside the safe area or unnecessarily cropped, fix it before rendering.

Priority: perfect mobile composition, visual clarity and professional TikTok framing.
Never sacrifice visibility for dramatic zooms.

## Technische Umsetzung (Pflicht in jedem Renderer)
- Safe Area in Pixeln: x 108–972, y 230–1536 (10 % / 12 % / 20 %).
- Kamera-Ziel = Mitte der Safe Area (y ≈ 883), nicht Bildmitte – siehe `Cam()` und
  `SAFE_*` in `src/termin/render.py`; neue Sketche übernehmen das.
- Untertitel: wortweise, in der Safe Area, unterste Zeile bei `SAFE_Y1 - 150`.
- Während der Arbeit: `SAFE=1 python3 render.py preview <zeiten…>` zeigt die Sperrzonen rot.
- Vor jeder Auslieferung: `python3 tools/safe_check.py <video.mp4>` ausführen und das
  Raster ansehen – jede Szene muss im roten Rahmen liegen. Erst dann committen/senden.
