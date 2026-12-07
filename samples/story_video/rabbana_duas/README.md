# Top 9 Rabbana du'as from the Qur'an (7 Dec 2026; made as a trial Reel, the owner posts it as a normal Reel)

After Instagram DgLGis3yO_7 (the same nine du'as; our own look). Owner: recitation instead of a voice, not a fast reciter,
a cover "EVERY MUSLIM MUST KNOW THESE DU'AS FROM QUR'AN" read in the first 3 s with "TOP 9 RABBANA DU'AS" small under it
(not read), no music.

```
# recitation + timings (audio-fetch), then
python3 make.py /tmp/out          # ~3 min, 150 s
```
- Each du'a runs from "Rabbana"/"Rabbi" to the end of its verse: the Arabic (KFGQPC Mushaf text, `arabic_display`), the
  meaning cut from "Our Lord"/"My Lord" to the end, both from scripts/ (content.get). Labels in `duas.json` are ours.
- Reciter: Alafasy (124 s for the nine). Husary would be 161 s, over 3 minutes with the rest; Minshawi's file is faster.
- Word times and the cut: CTC on the recordings (`tts/ctc_alafasy.json`). quran-align had 2:250's "Rabbana" 2.3 s early,
  so "qālū" came in with it. The reciter often runs the word before into "Rabbana"; the cut is at the quietest 10 ms in the
  0.18 s before CTC hears it, with a 50 ms fade in. Checked: faster-whisper on the finished video hears every du'a from
  "Rabbana", with nothing of the word before.
- Cover voice: Chatterbox (am_echo, emotion 0.6, cfg 0.5, Kokoro reference at speed 1.0, seed 1), "du'aas" spelled for the TTS.
- v2 (owner): a second cover "LEARN THEM IN 2 MINUTES" (read), each small line on top gets one quick pass of light, the end
  card is read: "Save this, and recite them every day, and follow The Halal Algorithm for more reminders." (the Follow button
  lights up while it is said). In 18:10 Alafasy reads up to "raḥmatan", then goes back to "faqālū" and reads to the end:
  `tts/ctc_alafasy.json` "reads" has the order as read with CTC times, and the lighting follows the reciter (faqālū is not
  shown); at the go-back the words lit so far fade a little and light again as they are read. A go-back shows as a word with
  an impossible CTC length (3.4 s for "rabbana").
- v3 (owner): a screen before the end card, "Which one do you recite the most? Comment its number." read (`tts/ask.flac`,
  same voice and seed as the covers), with the nine numbers lighting up one by one; the same line in the caption.
