# Sayyid al-Istighfar (Sahih al-Bukhari 6306), story + music Reel, 5 Dec 2026

After Instagram DfaDeZGsYPz (safideenn), made the way of `../two_stories_78_8/` (the owner's saved format). The reference
draws the Prophet ﷺ as a figure; we never do: the name sits in a turning star with a crown instead.

```
python3 build_script.py      # script.json + tts/*_lines.json, every hadith word cut from scripts/find.py data
python3 make.py /tmp/out     # ~3 min, 83.2 s video (inputs default to ./tts)
```

- Narration and the virtue: Chatterbox English, `cb_echo_e7` with seed 2 (seed 1 added a made-up word after n8).
- The du'a (v5, the one that works): SILMA, speed 0.62, seed 1, slowed to 0.92 in make.py. **Every phrase is read on its
  own and used whole: nothing added after it, nothing cut.** So that the engine does not drop the last short vowel at the
  pause ("ant", "mastaṭaʿt"), the TTS input writes it long, as a recited du'a draws it out: أَنْتَا, عَبْدُكَا, ٱسْتَطَعْتُو,
  صَنَعْتُو, عَلَيَّا. Also for the TTS only: `لاَ`→`لَا`, `إِلاَّ`→`إِلَّا`, `عَلَىَّ`→`عَلَيَّ`, `إِلَهَ`→`إِلَاهَ`, the silent connecting
  alif as ٱ (`فَٱغْفِرْ`, `مَا ٱسْتَطَعْتُ`); `tts/ar_tts_input.json`. Phrase 7 is read whole with its comma (alone, "فَٱغْفِرْ لِي"
  came out "farfir"); make.py adds 0.2 s of silence at that comma and holds the last ī ×1.3. The screen shows the source
  unchanged. Checked: faster-whisper on the finished video's own sound gives the du'a word for word.
  What failed before (owner heard each): one breath (SILMA stops between its own chunks); reading the next word, a filler
  (سُبْحَانَكَ) or كَذَلِكَ after a phrase and cutting it off (the last vowel already leans into that word: "ʿabduka-w",
  "anta-k", "anta-sub"); Edge Hamed (read أَبُوءُ as "abūk"); Chatterbox Multilingual Arabic (made-up words).
- The name سَيِّدُ الاِسْتِغْفَارِ is read in Arabic by SILMA (`n5a`); the English TTS said it wrong. "There is a du'a." is its own
  take, read alone at a normal pace (`n1`: "There is a dua.", emotion 0.6, cfg 0.5, Kokoro reference at speed 1.0, seed 1; it
  runs on without the hesitation the longer line had); the rest of the hook is `n1b` (emotion 0.5, cfg 0.5, seed 2). Closing: "And follow The Halal Algorithm for more reminders." is only said (`n10d`, emotion 0.5, the owner's pick); the Follow button lights up while it is said.
- On screen under each Arabic phrase: the transliteration from the source's English (its backtick for ʿayn shown as ʿ).
  The source has no phrase-by-phrase English meaning, so none is shown.
- Headline font: Oswald (OFL, `fonts/`), as in the reference.
