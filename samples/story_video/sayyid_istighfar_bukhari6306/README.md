# Sayyid al-Istighfar (Sahih al-Bukhari 6306), story + music Reel, 5 Dec 2026

After Instagram DfaDeZGsYPz (safideenn), made the way of `../two_stories_78_8/` (the owner's saved format). The reference
draws the Prophet ﷺ as a figure; we never do: the name sits in a turning star with a crown instead.

```
python3 build_script.py      # script.json + tts/*_lines.json, every hadith word cut from scripts/find.py data
python3 make.py /tmp/out     # ~3 min, 87.8 s video (inputs default to ./tts)
```

- Narration and the virtue: Chatterbox English, `cb_echo_e7` with seed 2 (seed 1 added a made-up word after n8).
- The du'a (v2, owner: "ent" for "ente", "mastatat" for "mastata'tu", "binimetike ala", "illai ent"): SILMA reads the whole
  du'a **in one breath** (`tts/dua_full.flac`, no commas: a pause made it drop the last vowel) with one extra word after it,
  slowed to 0.88; make.py cuts it into the 8 phrases just before the first word of the next phrase (CTC times,
  `tts/dua_ctc.json`, measured on the slowed audio) and cuts the extra word off. The TTS input moves a few marks to the
  standard spelling (`لاَ`→`لَا`, `إِلاَّ`→`إِلَّا`, `عَلَىَّ`→`عَلَيَّ`; `tts/ar_tts_input.json`); the screen shows the source unchanged.
  Also tried: Microsoft Edge Arabic voices (Hamed, Shakir; `edge_voice` configs) with and without Chatterbox VC into the echo
  timbre; Chatterbox Multilingual Arabic made up words.
- The name سَيِّدُ الاِسْتِغْفَارِ is read in Arabic by SILMA (`n5a`); the English TTS said it wrong. "du'a" in n1 is spelled
  "du'aa" for the TTS (`n1a`). Closing: "Follow The Halal Algorithm." is only said (`n10`); the Follow button lights up while it is said.
- On screen under each Arabic phrase: the transliteration from the source's English (its backtick for ʿayn shown as ʿ).
  The source has no phrase-by-phrase English meaning, so none is shown.
- Headline font: Oswald (OFL, `fonts/`), as in the reference.
