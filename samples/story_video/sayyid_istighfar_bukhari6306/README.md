# Sayyid al-Istighfar (Sahih al-Bukhari 6306), story + music Reel, 5 Dec 2026

After Instagram DfaDeZGsYPz (safideenn), made the way of `../two_stories_78_8/` (the owner's saved format). The reference
draws the Prophet ﷺ as a figure; we never do: the name sits in a turning star with a crown instead.

```
python3 build_script.py      # script.json + tts/*_lines.json, every hadith word cut from scripts/find.py data
python3 make.py /tmp/out     # ~3 min, 82.9 s video (inputs default to ./tts)
```

- Narration and the virtue: Chatterbox English, `cb_echo_e7` with seed 2 (seed 1 added a made-up word after n8).
- The du'a (v4, owner on v3: "ʿabduka-v", "ʿalayya-v", "anta-sub", "ilāha" short, hold "bidhanbī," and "lī"): every
  phrase is read by SILMA on its own, followed by كَذَلِكَ, which make.py cuts off at the quietest 10 ms in the 0.12 s before
  CTC hears it: the closure of its "k" is real silence, so nothing of it is left (the real next word "wa…" or "sub…" ran on
  into the phrase). Phrase 7 is read in two pieces with a 0.22 s pause at its comma, the last 0.13 s of voice of each slowed
  (×1.3 "bidhanbī", ×1.45 "lī"). TTS input only: `لاَ`→`لَا`, `إِلاَّ`→`إِلَّا`, `عَلَىَّ`→`عَلَيَّ`, `إِلَهَ`→`إِلَاهَ`, silent
  connecting alif as ٱ (`فَٱغْفِرْ`, `مَا ٱسْتَطَعْتُ`); `tts/ar_tts_input.json`. Seed 2 (seed 1 ran "faghfir lī" together).
  The screen shows the source unchanged. Before: one breath (SILMA stops between its own chunks), the real next word (runs on),
  Edge Hamed (read أَبُوءُ as "abūk").
- The name سَيِّدُ الاِسْتِغْفَارِ is read in Arabic by SILMA (`n5a`); the English TTS said it wrong. "du'a" in n1 is spelled
  "du'aa" for the TTS (`n1a`, emotion 0.5); the 0.15 s silence before "du'aa" is cut to 35 ms (`SHRINK`, owner: it hesitated). Closing: "And follow The Halal Algorithm for more reminders." is only said (`n10d`, emotion 0.5, the owner's pick); the Follow button lights up while it is said.
- On screen under each Arabic phrase: the transliteration from the source's English (its backtick for ʿayn shown as ʿ).
  The source has no phrase-by-phrase English meaning, so none is shown.
- Headline font: Oswald (OFL, `fonts/`), as in the reference.
