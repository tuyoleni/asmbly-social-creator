# Production Notes: Why 19th-Century Factory Bells Still Run Every School on Earth (v2)

- **Channel:** Asmbly (`@withasmbly`)
- **Output File:** `/home/antigravity/asmbly-social-creator/reels/renders/Why_Schools_Still_Ring_Factory_Bells_AvaMultilingual_v2.mp4`
- **Format:** `1080x1920`, `30 fps` (animated on twos from `Film15` at `dpr=0.85`, held cleanly to 30 fps via ffmpeg), `46.07 s`, H.264 (`crf=17`, `yuv420p`, `faststart`), AAC `256k`
- **Story Type:** Type B (Inside the System · present tense · "you" + historical 1806/1843 turn + mocking dialogue)
- **Voiceover:** Free Microsoft Edge Neural TTS (`en-US-AvaMultilingualNeural`), directed per-beat with expressive rate/pitch swings, tightened to `200 WPM`, word-for-word aligned via `faster-whisper` (`152` verified words), mastered to `-14.0 LUFS` / `-1.0 dBFS` true peak with stems in `voice/stems/`.

## Story Rewrite (v2)
- **Hook (0–5.2 s, 19 words):** *"In 1806, Napoleon crushed an army in one afternoon. That's why a brass bell still interrupts your math class."*
- **Historical & Honesty Note:**
  - **Verified facts:** Battle of Jena-Auerstedt (Oct 14, 1806, Napoleon defeated Prussia in one day); post-1806 Prussian compulsory schooling reforms (Frederick William III / Wilhelm von Humboldt) emphasizing discipline and standardized schedules; Horace Mann's 1843 Seventh Annual Report advocating the Prussian model in the United States, embraced alongside industrial factory schedules.
  - **Dramatized for story:** The factory bosses' short mocking line (*"Perfect," they said. "Send them straight to the looms."*) is clearly framed as dramatized dialogue representing industrial adoption of timed schedules.

## Visual QA Upgrades (v1 -> v2)
1. **Eliminated white neon character halos:** Reduced `LitCard` rim width (`uPx: 3.0`) and capped rim brightness (`0.88`) below bloom threshold; tuned practical light rim intensities.
2. **Fixed Foreman mustache/mouth collision:** Replaced colliding `mustache` + `beardStyle: 'stache'` with clean Victorian `walrus: true` mustache positioned cleanly above the mouth.
3. **Fixed ghostly mill floor reflections:** Added per-set `refl` strength (`0.16` dark oiled mill floor vs `0.36` varnished classroom oak).
4. **Upgraded 1843 Mill Looms:** Added cast-iron top arches, brass tension rods, cream woven cotton cloth beams + warp sheets, and spoked rotating flywheels so the 1843 mill reads unmistakably as an industrial textile factory.
5. **Eliminated all edge-sliced extras/props & peeking hat:** Repositioned S1 bell framing, moved Foreman back so S5 plaque shot is 100% clean, centered background classmates/workers cleanly inside S6/S7 frame borders, moved overhead pulley clear of the 1843 bell, raised `dpr` to `0.85`, and lowered single-word captions to `y=1320`.
6. **Automated Audits:** `cam_check` CLEAN (1383f), `overlap_check` CLEAN (1383f), `facecheck student foreman` CLEAN (0 leaks / 0 frozen heads).
