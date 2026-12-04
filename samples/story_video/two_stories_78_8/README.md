# Story + music Reel: "two stories written apart" (An-Naba 78:8), 4 Dec 2026

Owner, after v2: "Videodaki her şey gerçekten iyi. Bu şekilde belki başka şeyler üretebiliriz ... sisteme ayrı olarak kaydet".
The full write-up (reference analysis, every audio setting, what went wrong) is in `notes/owner_chat/video_playbook.md`,
section "hikâye + müzik (sinematik ses)". This folder renders the posted version again:

```
# 78:8 recitation (Alafasy) -> /tmp/pr_aud/audio/078008.mp3
gh api -X POST repos/sedatkaradag/test-repo/actions/workflows/audio-fetch.yml/dispatches -f ref=main \
  -f "inputs[reciter]=Alafasy_128kbps" -f "inputs[ayahs]=078008"
git clone -q --depth 1 -b drafts-audio https://github.com/sedatkaradag/test-repo /tmp/pr_aud
python3 samples/story_video/two_stories_78_8/make.py /tmp/out              # ~2 min, 53.9 s video
python3 samples/story_video/two_stories_78_8/make.py /tmp/out --stills=12,31,44
```

- `script.json`: our lines (`d` shown, `s` spoken), `verse_78_8` (recite, words of quran:78:8), `m78_8` (kind `meaning`:
  the text is filled from `reels.verse_meanings` at run time, never typed).
- `tts/*.flac`: the chosen take (Chatterbox, config `cb_echo_e7` in `tts/cb_lines.json`; the owner found onyx worse), `whisper_words.json` +
  `en_offsets.json` its faster-whisper word times. `ctc/078008.json`: Arabic word times of the recitation.
- `music.py`: the music bed, synthesized (no samples, no licence questions). `make.py` builds the timeline, mixes, films `page.html`.
- `samples/tts/cb_lines.py`: the Chatterbox script used on branch tts-work (copy).
