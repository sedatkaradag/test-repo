# Sayyid al-Istighfar (Sahih al-Bukhari 6306), story + music Reel, 5 Dec 2026

After Instagram DfaDeZGsYPz (safideenn), made the way of `../two_stories_78_8/` (the owner's saved format). The reference
draws the Prophet ﷺ as a figure; we never do: the name sits in a turning star with a crown instead.

```
python3 build_script.py      # script.json + tts/*_lines.json, every hadith word cut from scripts/find.py data
python3 make.py /tmp/out     # ~3 min, 82.0 s video (inputs default to ./tts)
```

- Narration and the virtue: Chatterbox English, `cb_echo_e7` with seed 2 (seed 1 added a made-up word after n8).
- The du'a (v3, owner on v2: a sound of the next word after phrases, "faağfirli", stops inside phrases): SILMA splits long
  text into chunks and stops between them, so each phrase is read **on its own, followed by the first word of the next
  phrase** (the filler سُبْحَانَكَ after the last), so its own last vowel is not dropped at a pause ("ant", "mastaṭaʿt").
  make.py cuts the extra word off at the quietest 10 ms in the 0.12 s before CTC hears it: not earlier, since the stop inside
  "an|ta", "mastaṭaʿ|tu" is quieter still and cutting there drops the last syllable. TTS input only: `لاَ`→`لَا`,
  `إِلاَّ`→`إِلَّا`, `عَلَىَّ`→`عَلَيَّ`, `إِلَهَ`→`إِلٰهَ`, and the silent connecting alif marked ٱ (`فَٱغْفِرْ`, `مَا ٱسْتَطَعْتُ`; take "B");
  `tts/ar_tts_input.json`. The screen shows the source unchanged. Edge Hamed read أَبُوءُ as "abūk": not used.
- The name سَيِّدُ الاِسْتِغْفَارِ is read in Arabic by SILMA (`n5a`); the English TTS said it wrong. "du'a" in n1 is spelled
  "du'aa" for the TTS (`n1a`, emotion 0.5). Closing: "Follow the Halal Algorithm for more." is only said (`n10b`, emotion 0.5); the Follow button lights up while it is said.
- On screen under each Arabic phrase: the transliteration from the source's English (its backtick for ʿayn shown as ʿ).
  The source has no phrase-by-phrase English meaning, so none is shown.
- Headline font: Oswald (OFL, `fonts/`), as in the reference.
