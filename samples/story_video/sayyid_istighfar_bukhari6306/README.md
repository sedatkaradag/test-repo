# Sayyid al-Istighfar (Sahih al-Bukhari 6306), story + music Reel, 5 Dec 2026

After Instagram DfaDeZGsYPz (safideenn), made the way of `../two_stories_78_8/` (the owner's saved format). The reference
draws the Prophet ﷺ as a figure; we never do: the name sits in a turning star with a crown instead.

```
python3 build_script.py      # script.json + tts/*_lines.json, every hadith word cut from scripts/find.py data
python3 make.py /tmp/out     # ~3 min, 80.9 s video (inputs default to ./tts)
```

- Narration and the virtue: Chatterbox English, `cb_echo_e7` with seed 2 (seed 1 added a made-up word after n8).
- The du'a: SILMA in Arabic, speed 0.72, seed 1, slowed to 0.88 in make.py (`ARTEMPO`); both SILMA takes were word for word
  right (faster-whisper ar), Chatterbox Multilingual Arabic made up words. Word times: CTC (`tts/dua_ctc.json`, measured at tempo 1).
- On screen under each Arabic phrase: the transliteration from the source's English (its backtick for ʿayn shown as ʿ).
  The source has no phrase-by-phrase English meaning, so none is shown.
- Headline font: Oswald (OFL, `fonts/`), as in the reference.
