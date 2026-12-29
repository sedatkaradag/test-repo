# Hand-made Reels (not part of the publishing pipeline)

Formats the owner posts by hand. Nothing here is read by the daily agent, the workflows or the
queue: these scripts only write a video to the folder you give them. Verse text and meanings always come
from `scripts/find.py` / `scripts/content.py` (never typed by hand); the questions, options and surah
names in the set files are ours.

| Format | Script | Length |
|---|---|---|
| **Qur'an Quiz (trivia)**: logo intro (drawn) -> 3 questions, 3 options, 5 s timer -> answer -> the verse that answers it, recited and lit word by word, answer word in light green in the Arabic and the meaning -> closing screen with the logo drawn again and the answers | `trivia/make_trivia.py` | ~55-65 s |
| **Finish the Ayah**: 4 rounds (MEDIUM, EASY, MEDIUM, HARD): the first part of the verse is recited, Arabic and meaning lit word by word, the rest hidden -> 4 options (the rest of this verse + endings of other verses, as find.py word ranges), 5 s timer -> right option marked, the rest recited and lit with the rest of the meaning -> score screen. No music. Audio cut by CTC word times (asr-work `words_<k>.json`), never by align.json | `finish_ayah/make_finish_ayah.py <repo> <audio> <ctc_dir> <out> <set>` | ~110 s |
| **Guess the Surah**: 4 rounds (MEDIUM, EASY, MEDIUM, HARD): the verse is recited and lit -> 4 s think bar -> answer + meaning -> score screen. Top line: "Can you name all 4 Surahs?", "Wait for the hard one" from the first answer, the challenge again at the last round | `guess_surah/make_guess_surah.py` | ~75-95 s |
| **Voice note** (Al-Isra 17:32): HIM / HER night panels → he types, each bubble turns into a red heart and flies to her phone → chat → the verse recorded as a voice note (Alafasy, words and meaning lit as recited) → sent → end card | `voice_note/make_voice_note.py` | ~29 s |
| **Story video, illustrated** (Bukhari 1968): flat faceless side-view characters in scenes, English TTS narration of the hadith word for word, word-by-word captions, name tags on first appearance | `story_video/salman_bukhari1968/make_story.py` | ~108 s |
| **Story video, congregation + cards** (Muslim 537): rows seen from behind fading into haze, shots of one world, Arabic phrase cards with the English, our hook / note / closing question | `story_video/muawiya_muslim537/make.py` | ~84 s |
| **Story + music: Sayyid al-Istighfar** (Bukhari 6306): hook, "less than a minute", the name in a turning star, the du'a phrase by phrase in Arabic (SILMA) lit word by word with the source's transliteration, the virtue read from the source with a morning/evening slider and the gate of Paradise | `story_video/sayyid_istighfar_bukhari6306/make.py` | ~81 s |
| **Story + music (cinematic)** (An-Naba 78:8, "two stories written apart"): our narration in Chatterbox TTS (am_echo clone, emotion 0.7), processed like a voice-over, our own A minor ambient bed with riser + boom at the key moments, verse recited and lit, then its meaning read by the TTS and lit word by word, closing question with chips | `story_video/two_stories_78_8/make.py` | ~55 s |
| **99 Names (tasbih)**: a ring of 99 beads, one name every 1.5 s (Arabic, transliteration, meaning, count, bar), Bismillah written into the ring at the start, Alhamdulillah at the end; bead click per name, bell at 33 and 66 | `tasbih/make_tasbih.py` | ~156 s |

## Making one

1. **Write a set file** (copy one from `trivia/sets/` or `guess_surah/sets/`).
   - trivia: `q`, `entry` (e.g. `quran:19:25`), `verses` (`["019025"]`), `options` (3), `answer` (0-based),
     `highlight` (the answer words exactly as they appear in the meaning, e.g. `["palm", "tree"]`),
     `ar_answer` (0-based word numbers of the answer in the Arabic; see below).
   - guess the surah: `level`, `entry`, `verses`, `options` (4 x `[english, arabic]`), `answer` (0-3).
   - Guess the Surah: the verse must not give the answer away. No word of the surah's name (or of the
     name people know it by: Al-Mulk is "Tabarak") in the verse, so not 67:1 or 87:1; and not the
     surah's famous opening (e.g. Ad-Duha starting "wa'd-duha"). A later verse of the same surah is fine.
   - Check the verse is not already in a quiz set below. Having been posted as a regular Reel does not matter.
2. **Get the recitation and word timings** (runs on GitHub, writes only the `drafts-audio` branch):
   ```
   gh api -X POST repos/sedatkaradag/test-repo/actions/workflows/audio-fetch.yml/dispatches -f ref=main \
     -f "inputs[reciter]=Alafasy_128kbps" -f "inputs[ayahs]=019025,020020,050038"
   # wait ~30 s, then
   git clone -q --depth 1 -b drafts-audio https://github.com/sedatkaradag/test-repo /tmp/aud
   ```
   Word timings (quran-align) exist for Alafasy, Sudais, Abdul Basit, Husary, Minshawi, Shuraym, Shatri,
   Hani Rifai, Tablawi; not for Dosari or Maher (those would light evenly, not with the voice).
   Check `align.json` has one entry per verse.
3. **Render** (from the repo root; about 3 min):
   ```
   python3 samples/trivia/make_trivia.py . /tmp/aud /tmp/out samples/trivia/sets/<set>.json
   python3 samples/guess_surah/make_guess_surah.py . /tmp/aud /tmp/out samples/guess_surah/sets/<set>.json
   ```
   Check frames (`t_*.jpg` / `g_*.jpg` are written next to the video) before sending.

Arabic word numbers for `ar_answer`:
```
python3 -c "import sys; sys.path.insert(0,'scripts'); import render as R; from content import get; print(list(enumerate(R._arabic_words(get('quran:50:38')['arabic_display']))))"
```

## 99 Names (tasbih)

`python3 samples/tasbih/make_tasbih.py . /tmp/out [seconds_per_name]` (default 1.5; about 8 min). No audio
fetch needed. The names come only from `tasbih/names_tirmidhi_3507.json`: the commonly recited list
(Tirmidhi 3507) as on sunnah.com, Arabic from the hadith text, transliterations and meanings from its
English translation (Darussalam), copied by script and checked character for character; name 1 is
"Allah". Do not edit the names, spellings or meanings by hand. The list itself is graded weak (the sahih
hadith is only that Allah has 99 names, Bukhari 2736), so captions call it "the 99 Names" and do not
attribute the list to the Prophet. Stills of every name are written to `<out>/frames/` for checking.

## Logo drawing

The drawing is computed by `make_trivia.py` from `assets/logo.png` (each stroke its own layer, then the
original image takes over at 1.72 s). Ready transparent frames (30 fps, 2.0 s) for other uses:
`logo_draw/frames_800/` (intro size) and `logo_draw/frames_478/` (closing size). For .mov files with alpha:
`python3 samples/logo_draw/export_logo.py . <out_dir>`.

## Voice note and story videos

Read `notes/owner_chat/video_playbook.md` first (the owner's feedback for each format).
- Voice note: `python3 samples/voice_note/make_voice_note.py . <audio_dir> <out>` with Alafasy 17:032 from
  audio-fetch (`inputs[ayahs]=017032`). Another verse needs the English split and the word map edited in the script.
- Story videos: the narration is made with Kokoro TTS on GitHub (`samples/tts/`, branch `tts-work` → `tts-out`);
  each story folder keeps its `script.json` (shown words + spoken forms) and its narration (`tts/*.flac` + word
  times `*.json`). `python3 samples/story_video/<story>/make*.py <out_dir> [until]` (Muslim 537: `build_script.py`
  makes `script.json` from the source text; `make.py <out> 0 --no-video` writes only the timeline; `snap.py`
  saves stills). The pages read fonts and the logo from `/home/claude/test-repo`.

## Sharing from the control panel

A finished video goes to the panel's "Elle gönderiler" section for the owner's approval
(`scripts/manual_post.py add ...`, then the asset upload and panel document in AGENT.md → "Elle gönderiler").
The owner presses "Paylaş" there and the regular publisher posts it; the used-verse lists below are then
updated by the sharing run. Posting by hand from the phone still works as before.

## Used verses

Full list with dates, captions and results: `notes/owner_chat/content_log.md` (also hadith used in videos).


- Guess the Surah, Sudais: 113:1-2, 2:201, 21:88 (Nov 3, 3 questions) | 36:82, 112:1-2, 94:5-6, 29:2 | 3:8, 108:1-3, 93:6-8, 25:63
- Guess the Surah, Alafasy: 95:4-6, 1:5, 2:152, 33:56 | 67:2, 55:13, 87:16-17, 13:28 (Nov 8) | 54:17, 103:2-3, 89:27-28, 31:18 (Nov 10) | 20:25-28, 99:7-8, 105:3-4, 40:60 (Nov 12) | 12:86, 109:6, 91:9-10, 14:7 (Nov 14) | 76:9, 110:3, 56:77-79, 57:3 (Nov 16) | 49:10, 106:3-4, 19:30, 61:2 (Nov 17) | 18:46, 107:4-5, 20:14, 62:10 (Nov 22) | 17:24, 112:3-4, 29:69, 23:115 (Nov 23) | 2:153, 113:4-5, 40:44, 65:3 (Dec 2) | 6:162, 109:2-3, 21:35, 35:15 (Dec 3) | 10:62, 110:2, 31:17, 53:39 (Dec 21) | 7:56, 100:6, 50:16, 59:22 (Dec 28) | 55:26-27, 93:4-5, 15:9, 33:41-42 (Dec 29)
- Finish the Ayah, Alafasy: 59:18, 2:156, 3:200, 2:32 (posted Dec 2) (options from 2:110, 2:173, 5:2, 2:245, 5:18, 23:79, 2:21, 2:52, 2:73, 2:127-129)
- Trivia, Alafasy: 37:142, 21:69, 97:3 (Nov 7) | 20:20, 19:25, 50:38 (Nov 8)
- Voice note: 17:32 (Alafasy, posted Nov 10); 49:6 (first draft, not posted)
- A to Z Islamic Quiz, TTS: Part 1, 13 letters, no verses (posted Nov 19) | Part 2, 12 letters, no verses (posted Nov 20) | new round Part 1, 13 letters, no verses, Chatterbox + SILMA (posted Dec 5) | new round Part 2, 12 letters, no verses, Chatterbox + SILMA (posted Dec 6)
- Who said it?, Alafasy · Minshawi · Husary: 21:87, 12:18, 37:102 (Nov 25)
- Story + music, two stories (trial Reel, posted by hand Dec 4): 78:8 (Alafasy), Chatterbox echo (Dec 4)
- Story video, eyebrows (trial Reel, pending): Bukhari 4886, 59:7, 39:53 (Alafasy), SILMA TTS (Dec 3)
- Story videos (hadith): Bukhari 1968 (posted Nov 11), Muslim 537 (in revision)

## Caption (the one that was posted)

```
3 questions from the Qur'an. 5 seconds each.

Lock in your answer before the timer runs out, then hear the verse that answers it.

Comment your score below (?/3) and send this to a friend to compare.

Verses: <Surah> <s:v> · <Surah> <s:v> · <Surah> <s:v>
Recitation: Mishary Rashid Alafasy

Follow @thehalalalgorithm for more.

#quran #quranquiz #islamicquiz #quranverses #islam #muslim #alafasy #learnquran
```
