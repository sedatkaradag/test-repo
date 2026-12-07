# Tasbih climb (trial Reel)

A figure climbs 100 clouds, one jump per "Subhan Allah wa bihamdihi"; a counter and bar go 1 to 100
(milestone colors at 25/50/75, flash at 100). At 100 it reaches a green island in the light and raises
its arms, then the Prophet's words are read and shown as karaoke.

- Text: `build_script.py` slices the dhikr and the saying from Sahih al-Bukhari 6405 and the meaning
  from Jami` at-Tirmidhi 3466 (scripts/find.py), writes `script.json`. Nothing typed by hand.
- Voice: Chatterbox `cb_echo_e6_c5_s3_r100` (am_echo, ref 1.0, ex 0.6, cfg 0.5, seed 3) for the English
  lines; SILMA speed 0.72 seed 1 for the dhikr (`tts/silma_lines.json`). Takes picked with whisper.
- `tts/<id>.flac` + `<id>_words.json` for hook, said, h1, h2, follow; `tts/dhikr.flac`.
- `python3 make.py OUT [--stills=2.5,36,117.6]` renders `OUT/tasbih_climb.mp4` (about 137 s).
  Sound: synthesized wind, whoosh, landing thump/puff, a bell per count (louder every 10), chords at
  25/50/75, swell at 100. No music. The voice goes through the usual VCHAIN.
- No depiction of the Prophet or of Paradise; the island is only "the light at the top".
- `caption.txt`: the caption used in manual/2026-12-07-tasbih-climb-bukhari-6405.
